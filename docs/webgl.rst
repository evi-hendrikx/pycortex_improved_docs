WebGL viewer
============

The WebGL viewer shows data on a subject's cortical surface in a web
browser. You can drag a slider to unfold the brain from folded to inflated
to flat, which builds a sense of how the flatmap corresponds to the folded
cortex. In the viewer you can:

- adjust camera angle and zoom in real time
- toggle display of ROIs and various labels
- switch between multiple datasets
- flatten and inflate cortical surface
- play back time-series data
- create scripted animations
- select points by clicking on them
- switch between colormaps

.. Hidden until pycortex-roidraw is finalized:
   .. seealso::

      You can draw, edit, and export ROIs directly in the WebGL viewer with the
      :doc:`pycortex-roidraw </roidraw>` add-on.


Opening a viewer
----------------

There are two kinds of viewer. A **dynamic viewer**, from
:func:`cortex.webgl.show` (alias ``cortex.webshow``), is served by your
Python process and lasts as long as it does::

    import cortex

    volume = cortex.Volume.random("S1", "fullhead")
    viewer = cortex.webshow(volume)

A **static viewer**, from :func:`cortex.webgl.make_static`, is a directory
with an ``index.html`` and the data, which you can keep, share or put on a
website::

    cortex.webgl.make_static("my_viewer", volume)

Open it through a web server, not by double-clicking ``index.html`` (the
browser refuses to load the data from ``file://`` paths). Locally,
``python -m http.server`` in that directory is enough.

Both take any :doc:`dataview </dataset>`, or a dict of named dataviews to
switch between in the viewer (with **+**/**-**). A 4D ``Volume`` or 2D
``Vertex`` is played back as a movie; see :doc:`/features/timeseries_panel`
to plot the timecourse of one voxel. Useful options:

* ``overlays_visible`` / ``labels_visible``: which overlay layers (``'rois'``,
  ``'sulci'``, …) and labels are shown at the start.
* ``types``: extra surface types to include, ``('inflated',)`` by default.
* ``recache=True``: rebuild the compressed surfaces, e.g. after changing a
  subject's surfaces or ``overlays.svg``.
* ``show`` only: ``open_browser``, ``port``, ``autoclose``, and
  ``pickerfun``, a function called with the voxel, vertex and hemisphere
  of every point you click.
* ``make_static`` only: ``anonymize=True`` renames the subject's files for
  public sharing; ``html_embed=False`` keeps the scripts as separate files
  instead of inlining them into ``index.html``.

See :ref:`sphx_glr_auto_examples_webgl_single_dataset.py`,
:ref:`sphx_glr_auto_examples_webgl_multiple_datasets.py` and
:ref:`sphx_glr_auto_examples_webgl_static.py`.


Controlling the viewer from Python
----------------------------------

``cortex.webshow`` returns a handle to the open browser tab::

    viewer = cortex.webshow(volume)
    viewer.getImage("brain.png", size=(1920, 1080))  # screenshot
    viewer.addData(other=other_volume)                # push more data
    viewer.save_view("S1", "my_view")                 # save the camera view
    viewer.get_view("S1", "my_view")                  # and restore it

``addData`` shows new dataviews without restarting the viewer; passing a
name that is already shown replaces it, so one map can be updated in a
loop. A page reload keeps everything added so far. The data must belong to
a subject the viewer was opened with, as surfaces cannot be added to a
running viewer (``ValueError`` otherwise).

``viewer.makeMovie`` renders an animation between keyframes to PNG frames.
See :doc:`/features/camera_views_animations` for saved views and
animations.

To render images in a script without opening a browser, use
:func:`cortex.export.save_3d_views` or :func:`cortex.export.plot_panels`
with ``headless=True`` (needs Playwright); see
:ref:`sphx_glr_auto_examples_webgl_plot_panels_headless.py`.


Using the viewer
----------------

Drag to rotate the brain (or to pan, once it is flat), shift-drag to pan,
and scroll or pinch to zoom. Press **h** for the keyboard shortcuts, and
use the **Open Controls** button in the upper right corner for display
options. The full lists are in :doc:`webgl_controls`.

For how the viewer renders data with :term:`pixel-wise sampling`, and the
design behind it, see the :ref:`pycortex paper <citation>`.
