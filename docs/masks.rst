Masks
=====

A :term:`mask` selects the voxels of a functional volume that lie near the
cortex, for one subject and :doc:`transform <transforms>`. Modeling only
those voxels is much cheaper than modeling the whole volume. A mask is a
boolean ``(z, y, x)`` array on the transform's reference grid, cached in the
transform's directory as ``mask_{type}.nii.gz``.

For a worked example of what a mask looks like against its reference image,
and how it turns a 1D array of per-voxel values into a :class:`cortex.Volume`,
see :ref:`sphx_glr_auto_examples_quickstart_plot_mask_and_transform.py`.


.. _mask-types:

Mask types
----------

The simplest mask would take the voxel nearest each surface vertex, but
pycortex's :term:`pixel-wise sampling` can read voxels that no vertex falls
in. The other mask types are therefore more generous, selecting voxels by
their distance to the surface or by what a line through the cortex samples:

* ``'nearest'``: only the voxels the fiducial surface's vertices fall in
  (the voxels a ``'nearest'`` :doc:`mapper <mapping>` reads). The most
  conservative option.
* ``'thin'``: voxels within 2 mm of the fiducial surface.
* ``'line_nearest'``: the voxels sampled along the line from the white
  matter to the pial surface at each vertex (the voxels a
  ``'line_nearest'`` mapper reads), i.e. every voxel the cortical ribbon
  passes through.
* ``'cortical'``: voxels whose distance to the fiducial surface is at most
  the local cortical thickness (requires the ``wm`` and ``pia`` surfaces).
  Since the fiducial surface runs through the middle of the cortex, this is
  the ribbon plus about half a thickness on either side.
* ``'thick'``: voxels within 8 mm of the fiducial surface. This is the
  default, because EPI scans are distorted by field inhomogeneity and never
  perfectly co-register with the anatomical scan, so a generous margin makes
  it less likely that true cortical signal is excluded. It also keeps a fair
  amount of white matter and skull; switching to ``'thin'`` is a reasonable
  way to cut down the number of voxels once you trust the alignment.

For selecting voxels inside surface ROIs rather than by distance to the
surface, see :func:`cortex.utils.get_roi_masks`.


Getting a mask
--------------

::

    import cortex
    mask = cortex.db.get_mask('S1', 'fullhead', 'thick')

The first time a mask type is requested, ``get_mask`` generates it with
:func:`cortex.utils.get_cortical_mask` and saves it in the transform's
directory; later calls read the saved file.


.. _masked-data:

Using masked data
-----------------

Masked data holds only the voxels inside a mask, in the mask's voxel order::

    mask = cortex.db.get_mask('S1', 'fullhead', 'thick')
    masked = data[mask]            # 1D, one value per voxel in the mask
    vol = cortex.Volume(masked, 'S1', 'fullhead')

:class:`cortex.Volume` accepts 1D masked data, or 2D ``(t, v)`` for a time
series. It finds the mask by looking for a saved mask of this transform with
the same number of voxels. If there is none, pass ``mask=``, either the
boolean array or the name of a mask type. Unmasking only works with exactly
the mask the data was made with, which is why custom masks are best saved
in the filestore.


Saving a custom mask
--------------------

::

    import cortex
    cortex.db.save_mask(subject, xfmname, masktype, mask)

``mask`` must have the shape of the transform's reference image. The mask
is saved as ``mask_{masktype}.nii.gz``; ``save_mask`` refuses to overwrite
an existing mask of the same type.
