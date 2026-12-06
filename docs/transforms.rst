Transforms
==========

The anatomical surfaces in the :doc:`filestore <database>` and a functional
scan don't start out in the same coordinate space. A :term:`transform`
records the mapping between them: an **affine** matrix that always goes
from the subject's **fiducial** surface space to one functional scan's space.
Each transform belongs to one subject and has a name, unique for that
subject (e.g. ``fullhead``). Compute one with :doc:`align`, or save one
from your own pipeline (see :ref:`adding-transforms`).

Two representations of the same transform are stored:

* **magnet** maps fiducial surface coordinates to the functional scan's
  scanner ("magnet isocenter") coordinates, in millimetres. It doesn't
  depend on how the reference image's voxels are indexed, so it is the
  natural form for a matrix from your own pipeline (e.g. the identity when
  both scans already share scanner coordinates).
* **coord** is the same transform followed by the inverse of the reference
  image's own affine (``nibabel``'s ``affine``), so it lands directly on
  voxel *indices* of the :term:`reference image`. Pycortex uses it to look
  up which voxel a surface point falls in, for :doc:`masks <masks>`,
  :doc:`mappers <mapping>` and flatmaps.

``cortex.db.save_xfm`` derives one from the other, so they always agree as
long as you save transforms through pycortex. Editing ``matrices.xfm`` by
hand can leave them describing two different alignments, which silently
misaligns masks, flatmaps and the viewer.

Each transform lives in its own directory in the :doc:`filestore <database>`,
``{subject}/transforms/{name}/``:

* ``matrices.xfm``: a JSON file with two 4x4 matrices, under the keys
  ``magnet`` and ``coord``.
* ``reference.nii.gz``: a copy of the reference image (usually EPI) the transform
  was computed against. Any image nibabel can read is accepted and converted
  to NIfTI; for a 4D image only the first volume is kept. Storing it allows
  visual validation and tweaking of the alignment using :doc:`align`.
* ``mask_{type}.nii.gz``: :doc:`masks <masks>` cached for this
  transform. ``save_xfm`` refuses to change a transform that already has
  masks, since they were computed from the old alignment.

See :ref:`sphx_glr_auto_examples_quickstart_plot_mask_and_transform.py` for
a runnable example with a transform, its reference image and a mask.


Accessing transforms
~~~~~~~~~~~~~~~~~~~~
::

    import cortex
    xfm = cortex.db.get_xfm('S1', 'fullhead')                    # coord (default)
    xfm = cortex.db.get_xfm('S1', 'fullhead', xfmtype='magnet')

This returns a :class:`cortex.xfm.Transform`; its ``.xfm`` attribute holds
the 4x4 matrix. See :ref:`database-access` for browsing transforms through
attributes and tab completion.


.. _adding-transforms:

Adding new transforms
~~~~~~~~~~~~~~~~~~~~~
The functions in :doc:`align` compute a transform and save it for you. To
save one from elsewhere (any 4x4 affine, an FSL or FreeSurfer matrix, or
functional data already in anatomical space), see :ref:`import-transforms`.

