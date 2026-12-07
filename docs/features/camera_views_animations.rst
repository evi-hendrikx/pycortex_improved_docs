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


Using it
~~~~~~~~

Open a viewer, e.g. ``cortex.webshow(cortex.Volume.random("S1", "fullhead"))``,
and click a view under **camera > views** to jump to it. Every subject has
the views listed under `Default views`_.

Saving views
^^^^^^^^^^^^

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
^^^^^^^^^^

The **create animation** button opens the animation panel:

1. Set the current frame with the slider (frames that already hold a
   keyframe are marked with a yellow dot).
2. Pose the brain and press **add keyframe**. Repeat for the next pose; the
   frames in between are interpolated (see `Smoothing`_).
3. **play animation** previews the result at the chosen frame rate.
4. **render animation** builds the movie in the browser and downloads it,
   like **Save image**, to the computer running the browser (see
   `Rendering`_). This also works in static viewers.

To render from Python instead, with the same smoothing options::

    viewer.make_movie_views(animation, interpolation="Bezier")


Options
~~~~~~~

Default views
^^^^^^^^^^^^^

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

Smoothing
^^^^^^^^^

The **smoothing** dropdown in the animation panel sets how the motion runs
through each keyframe. Each keyframe has its own setting, covering both how
the animation arrives at it and how it leaves; the dropdown shows the
setting of the keyframe under the playhead.

=========================  ====================================================
Option                     Effect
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

All are in the render form.

=========================  ====================================================
Option                     Effect
=========================  ====================================================
PNG frames (.zip)          One lossless PNG per frame, transparent outside the
                           brain. Use these when frames must match a flatmap
                           from ``cortex.quickflat.make_png``.
match quickflat size       Frames flat keyframes the way
                           ``cortex.quickflat.make_png`` does.
MP4 video                  H.264, lossy, on a black background. Only
                           available when the viewer is opened on
                           ``localhost`` or over ``https``.
=========================  ====================================================


See also
~~~~~~~~

* :doc:`/webgl` for opening a viewer, and :doc:`/webgl_controls` for its
  other controls.
* :doc:`/database` for the ``views`` directory.
* :func:`cortex.export.save_3d_views` for saving views of a dataset to
  image files from a script.


Implementation notes
~~~~~~~~~~~~~~~~~~~~

Details for scripting the viewer and for developers. The docstrings named
here have the full story.

* **Default views** come from
  ``cortex.export.save_views.default_subject_views``, the same tables
  :func:`cortex.export.save_3d_views` uses. Each view but ``flat`` is
  fitted to the subject's surfaces the first time a viewer opens it, and
  cached as ``default_view_framing.json`` in the subject's cache directory
  (see ``default_view_framing``).
* **The flat view** stores no camera angle or zoom. Setting it from Python
  with ``_set_view`` leaves the camera where it is; ``handle.fit_flat_view()``
  frames it the way ``quickflat`` frames its image, and ``getImage`` then
  re-frames it for the image it writes.
* **Camera targets.** Views store one target for the folded brain
  (``camera.target``) and one for the flatmap (``camera.flat_target``), so
  animating into the flat view and back returns the brain to where it
  started.
* **Saved views**: see the ``retrieve_new_views`` and ``save_new_views``
  docstrings.
* **Interpolation.** A keyframe's own ``interpolation`` key sets its
  smoothing. The browser and ``cortex.webgl.interpolation`` share their
  arithmetic, so a movie rendered from Python matches the preview. The older
  whole-animation easings ``"linear"``, ``"smoothstep"`` and
  ``"smootherstep"`` still work, but cannot be combined with per-keyframe
  modes.
* **Rendering.** The server writes nothing; files land in the browser's
  downloads (``brainmovie/brainmovie_00000.png``, …). A zip holds at most
  65,535 frames and 4 GiB. MP4 is encoded by the browser (WebCodecs), which
  needs a secure context; an odd width or height gets one extra row or
  column of black.
