Surface-defined ROIs
====================

Pycortex defines ROIs as closed paths drawn by hand on a subject's flatmap,
saved in its ``overlays.svg`` and edited with Inkscape. Drawing on the
flatmap shows the whole cortex at once, with no folds hiding the boundary,
and lets you place a boundary by eye on a spatial pattern such as a
reversal in a retinotopic map. Thresholding a statistical map in the volume
instead tends to give noisy, discontinuous blobs that ignore the folded
cortical sheet. Because the drawing belongs to the subject, not to a
dataset or transform, one ROI applies to every dataset for that subject,
and pycortex can turn it into either a voxel mask or a set of surface
vertices (see `Using ROIs`_ below).

.. Hidden until pycortex-roidraw is finalized. Restore in the paragraph above,
   after "edited with Inkscape":
   (or, interactively in the browser, with `pycortex-roidraw
   <https://github.com/gallantlab/pycortex-roidraw>`_ — see :doc:`roidraw`)

Where ROIs are stored
---------------------

Each subject has one ``overlays.svg``, drawn on top of the flatmap. Its
layers (Inkscape layers, i.e. SVG groups) are:

* ``rois``: a ``shapes`` sub-layer with one sub-layer per ROI, named after
  the ROI and holding its closed path(s), and a ``labels`` sub-layer.
* ``sulci``: the same structure, for sulci.
* ``cutouts``: regions for :doc:`clipping a flatmap <quickflat>`.
* ``data``: flatmap images of your data, added with ``cortex.add_roi`` as a
  guide for drawing.
* ``display``: the same structure as ``rois``, empty by default, for other
  outlines you want drawn on the flatmap.

Importing a new flatmap deletes ``overlays.svg`` (see :doc:`flattening`),
since the ROIs are drawn in flatmap coordinates; keep a copy of it before
you re-flatten.


Drawing ROIs in Inkscape
------------------------

Show the data you want to draw from on the flatmap, and open it in
`Inkscape <https://inkscape.org/>`_::

    import cortex

    # contrast: a (z, y, x) array, e.g. a localizer t map
    volume = cortex.Volume(contrast, "S1", "fullhead", vmin=-5, vmax=5)
    cortex.add_roi(volume, name="FFA")

``add_roi`` renders ``volume`` as a flatmap image, adds it to the ``data``
layer (hiding the images added before), creates an empty ``FFA`` sub-layer
under ``rois`` > ``shapes``, and opens ``overlays.svg`` in Inkscape. Select
the ``FFA`` layer, draw a closed path around the region, then save the file
and close Inkscape.

Call ``add_roi`` again for each contrast or ROI. ``add_path=False`` adds
only the image, without a new ROI sub-layer; ``open_inkscape=False`` adds
it without opening Inkscape.

.. Hidden until pycortex-roidraw is finalized:
   To draw ROIs and sulci in the WebGL viewer instead, without Inkscape, see
   :doc:`roidraw`.


Using ROIs
----------

**On the flatmap and in the viewer.** :doc:`Static flatmaps <quickflat>`
show ROI outlines and labels by default (``with_rois``, ``with_labels``;
``roi_list`` picks a subset), and so does the :doc:`WebGL viewer
<webgl>` (``overlays_visible``, ``labels_visible``).

**As vertices.** :func:`cortex.get_roi_verts` returns the vertex indices
inside each ROI, numbered across both hemispheres (left first)::

    verts = cortex.get_roi_verts("S1", ["FFA", "V1"])   # {"FFA": array([...]), ...}
    masks = cortex.get_roi_verts("S1", "FFA", mask=True)  # boolean, one per vertex

See :ref:`sphx_glr_auto_examples_utils_plot_get_roi_vertices.py`.

**As voxels.** :func:`cortex.get_roi_masks` returns a ``(z, y, x)`` mask per
ROI for a transform::

    masks = cortex.get_roi_masks("S1", "fullhead", roi_list=["FFA"])

``gm_sampler`` sets which voxels count as gray matter: ``'cortical'``
(default), ``'thin'`` or ``'thick'`` (see :ref:`mask-types`), or a number,
the distance from the fiducial surface (1-3 is reasonable). ``'cortical-liberal'`` and
``'cortical-conservative'`` are mapper-based and give the fraction of each
voxel inside the ROI (0-1) unless you pass a ``threshold``.
``return_dict=False`` returns a single volume with one integer index per
ROI instead, negative in the left hemisphere, plus a dict of the indices
(mapper-based samplers then need a ``threshold``). See :ref:`sphx_glr_auto_examples_utils_plot_roi_voxel_mask.py`
and :ref:`sphx_glr_auto_examples_utils_plot_roi_voxel_index_volume.py`.
