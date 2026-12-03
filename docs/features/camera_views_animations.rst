Camera views and animations
===========================

In the :doc:`/webgl`, the **camera > views** menu jumps to standard or saved
camera angles, and the **create animation** panel turns a series of poses
into a movie. Views are stored in the subject's ``views`` directory; see
:doc:`/database`.

.. Made by make_camera_views_animations_gif.py in this directory.

.. image:: camera_views_animations.gif
   :width: 100%
   :align: center
   :alt: Views picked from the camera > views menu are added as keyframes in
         the animation panel, marked as dots on its frame slider. Played
         back, the brain moves from the left to the right side, inflates,
         turns to look from above, flattens, and returns.


Default views
~~~~~~~~~~~~~

Every subject has these views under **camera > views**, even before you
save any:

=========================  ====================================================
View                       Shows
=========================  ====================================================
``dorsal``                 From above, frontal lobe towards the top of the
                           image, the subject's right on the right.
``ventral``                From below, frontal lobe towards the top.
``lateral_left``           From the left, brain upright.
``lateral_right``          From the right, brain upright.
``*_inflated``             The same four angles on the inflated surface.
``flat``                   The flattened surface. Omitted for a subject with
                           no flat surface, which also puts the ``_inflated``
                           views at full inflation rather than half.
=========================  ====================================================

Each view frames the brain the same way every time, so rendering it again
gives the same image. The ``flat`` view frames the flatmap the way
``cortex.quickflat.make_png`` does.

To change a default for one subject, save your own view under the same
name; it replaces the default for that subject only::

    viewer.save_view(subject, "dorsal", is_overwrite=True)


Saving views
~~~~~~~~~~~~

Every view stored for the subject(s) a viewer displays appears as a button
under **camera > views**, also in static viewers made with
``cortex.webgl.make_static``.

The **save view** button in the same menu captures the current view under
a name you choose. It stays in the browser until you write it to the
filestore from Python::

    new_views = viewer.retrieve_new_views()   # {name: view parameters}
    viewer.save_new_views()                   # write them to the views directory

``save_new_views`` takes ``subject`` (default: the first subject displayed),
``names`` to save only some views, and ``is_overwrite=True`` to replace
views of the same name.


Animations
~~~~~~~~~~

The **create animation** button opens the animation panel:

1. Set the current frame with the slider (frames that already hold a
   keyframe are marked with a yellow dot).
2. Pose the brain and press **add keyframe**. Repeat for the next pose; the
   frames in between are interpolated.
3. **play animation** previews the result at the chosen frame rate.
4. **render animation** builds the movie in the browser and downloads it,
   like **Save image**, to the computer running the browser. This also
   works in static viewers.

Smoothing
^^^^^^^^^

The **smoothing** dropdown sets how the motion runs through each keyframe.
Each keyframe has its own setting, covering both how the animation arrives
at it and how it leaves; the dropdown shows the setting of the keyframe
under the playhead.

=========================  ====================================================
Option                     Behaviour
=========================  ====================================================
bezier (smooth)            Default. Velocity carries smoothly through the
                           keyframe and the brain never swings past the pose
                           you set.
cubic hermite (smooth)     Very nearly the same curve as bezier.
linear                     Straight lines between keyframes; the motion
                           changes direction abruptly at each keyframe.
bezier in, hold            Arrive smoothly, then freeze on this pose until the
                           next keyframe.
hermite in, hold           As above, arriving along a Hermite tangent.
linear in, hold            Arrive in a straight line, then freeze.
linear in, bezier out      Arrive in a straight line and ease out. May swing
                           past the next pose.
linear in, hermite out     As above with a Hermite. May swing past the next
                           pose.
=========================  ====================================================

The "linear in, … out" options carry the incoming speed out of the keyframe,
which gives a sense of momentum but means the camera may not stop exactly
where you put it.

Rendering
^^^^^^^^^

Choose the format in the render form:

* **PNG frames (.zip)**: one lossless PNG per frame, transparent outside the
  brain. Use these when frames must match a flatmap from
  ``cortex.quickflat.make_png``, and tick **match quickflat size** so flat
  keyframes are framed the same way.
* **MP4 video**: H.264, lossy, on a black background. Only available when
  the viewer is opened on ``localhost``, over ``https``, or from a local
  file.

To render from Python instead, with the same smoothing options::

    viewer.make_movie_views(animation, interpolation="Bezier")


See also
~~~~~~~~

* :doc:`/webgl` for opening a viewer, and :doc:`/webgl_controls` for its
  other controls.
* :doc:`/database` for the ``views`` directory.
* :func:`cortex.export.save_3d_views` for saving views of a dataset to
  image files from a script.


Implementation notes
~~~~~~~~~~~~~~~~~~~~

Details for scripting the viewer and for developers.

**Default views.** They are built from the same tables
:func:`cortex.export.save_3d_views` uses, and can be inspected from
Python::

    from cortex.export.save_views import default_subject_views
    default_subject_views()["dorsal"]
    default_subject_views(subject="S1")["dorsal"]   # with S1's framing

Each view but ``flat`` fixes the camera's aim and distance: the camera aims
at the middle of the surface the view shows, from the distance at which
that brain fills 85% of a 4:3 frame (``FRAMING_FILL`` and
``FRAMING_ASPECT`` in ``cortex.export.save_views``); a wider window simply
has more room either side. Because brains differ in size, and inflated
surfaces in shape, this is fitted to each subject's surfaces, as the viewer
lays them out, the first time a viewer opens that subject. It is cached as
``default_view_framing.json`` in the subject's cache directory and refitted
when a surface file changes.

**The flat view.** It names no camera angle, because the controls hold the
camera square-on to a flat surface and discard any azimuth and altitude
(unless the surface's ``allow_tilt`` is on). Leaving them out keeps an
animation from spinning the brain as it flattens, and from overwriting the
folded angle it returns to when it unfolds; flat views and keyframes
captured in the viewer leave them out for the same reason. It carries no
zoom either: clicking it frames the flatmap the way ``quickflat`` frames
its image, looking at the middle of the flatmap from the distance at which
the field of view spans it. Rendered at quickflat's pixel size, the frame
is the PNG ``make_png`` writes, at the same position and scale (a plane
square-on to the perspective camera projects as a uniform scaling).

This framing is only applied on request. Setting the flat view from Python
with ``_set_view`` leaves the camera where it is, so
:func:`cortex.export.save_3d_views` and other scripts render as before; ask
for it with ``handle.fit_flat_view()``, and ``getImage`` then re-frames it
for the image it writes, whatever the window shape. In the render form,
**match quickflat size** fills in the subject's quickflat size and frames
flat keyframes for it, including existing ones; typing another size frames
them for that size instead. A view saved under the name ``flat`` replaces
all of this, framing included, since a saved view records its camera
distance.

**Camera targets.** The camera keeps two targets (the point it orbits and
looks at), one for the folded brain and one for the flatmap, and moves
between them as the surface unfolds. Views store them as ``camera.target``
(folded) and ``camera.flat_target``, so animating from a folded pose into
the flat view and back returns the brain exactly to its starting place. The
flat target starts at the middle of the flatmap. A flat view saved before
``camera.flat_target`` existed stores its flat target as ``camera.target``,
and is still read that way.

**Saved views.** ``retrieve_new_views`` returns views in the same format as
``viewer._capture_view()``. ``save_new_views`` returns a dict mapping each
name to the file it was written to. A stored view is no longer "new": it
moves into the **camera > views** menu of the running viewer and is not
returned by ``retrieve_new_views`` again, so calling ``save_new_views``
twice does not rewrite the same files.

**Interpolation.** A keyframe's own ``interpolation`` key sets its smoothing,
which is what the panel does. The browser and ``cortex.webgl.interpolation``
share their arithmetic, so a movie rendered from Python matches the preview
in the viewer. The older whole-animation easings ``"linear"``,
``"smoothstep"`` and ``"smootherstep"`` still work, but ease each pair of
keyframes separately and cannot be combined with per-keyframe modes.

**Rendering.** The server writes nothing; the file lands wherever the
browser saves downloads. PNG frames are named after the animation's frame
numbers inside a folder named after the movie
(``brainmovie/brainmovie_00000.png``, …); a zip holds at most 65,535 frames
and 4 GiB, so render a shorter range of frames for larger movies. MP4 is
encoded by the browser itself (WebCodecs), which browsers only allow in a
secure context. The largest size depends on the browser's encoder, and a
size it cannot encode is refused before rendering starts; an odd width or
height gets one extra row or column of black, since H.264 needs even
dimensions.
