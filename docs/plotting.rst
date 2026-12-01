Pipeline for plotting data
==========================

Once a subject has surfaces and a transform (see :doc:`subject_setup`),
plotting takes two steps: wrap your data in a :term:`dataview`, then show it.
Everything after that is optional.

With the bundled ``S1`` subject::

    import cortex
    import matplotlib.pyplot as plt

    # Replace with your own data, e.g.
    # cortex.Volume(my_array, "S1", "fullhead", cmap="RdBu_r", vmin=-3, vmax=3)
    volume = cortex.Volume.random("S1", "fullhead", cmap="RdBu_r", vmin=-3, vmax=3)

    cortex.quickshow(volume)   # static flatmap
    plt.show()

    cortex.webshow(volume)     # interactive viewer in the browser


**1. Wrap your data in a dataview (required)**

Data in the functional scan's voxel space goes in a ``cortex.Volume``, with
the subject and transform name. Data with one value per surface vertex goes
in a ``cortex.Vertex``, with only the subject. A NIfTI filename works in
place of an array, and ``Volume`` also takes :ref:`masked data
<masked-data>`. See :doc:`dataset`.


**2. Show it (required)**

* ``cortex.quickshow`` draws a static flatmap with matplotlib, for figures
  and image files (``make_png``, ``make_svg``). See :doc:`quickflat`.
* ``cortex.webshow`` opens the interactive WebGL viewer in a browser;
  ``cortex.webgl.make_static`` saves one you can share. See :doc:`webgl`.


**Optional**

* **Colormap**: set ``cmap``, ``vmin`` and ``vmax`` on the dataview
  (default ``RdBu_r``). To show two values per point, use ``Volume2D`` or
  ``Vertex2D`` with a 2D colormap. See :doc:`colormaps`.
* **Layers**: ROI outlines, sulci, curvature and more on the flatmap. See
  :ref:`quickflat layers <quickflat-layers>`.
* **Several maps at once**: pass a dict of dataviews to ``webshow`` to
  switch between them, or save them together in a ``cortex.Dataset``. See
  :doc:`dataset`.

For a full script, see
:ref:`sphx_glr_auto_examples_quickstart_plot_pipeline_overview.py`.
