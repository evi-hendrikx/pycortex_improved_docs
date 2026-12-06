Transforms
==========

The anatomical surfaces in the :doc:`filestore <database>` and a functional
scan don't start out in the same coordinate space. A :term:`transform`
records the mapping between them: an **affine** matrix that always goes
from the subject's **fiducial** surface space to one functional scan's space.
Each transform belongs to one subject and has a name, unique for that
subject (e.g. ``fullhead``). Compute one with :doc:`align`, or save one
from your own pipeline (see :ref:`adding-transforms`).

Two representations of the same transform are stored, and they answer two
different questions:

* **magnet** maps fiducial surface coordinates to the functional scan's
  scanner ("magnet isocenter") coordinates, in millimetres. It doesn't
  depend on how the reference image's voxels are indexed, so it is the
  natural form for a matrix from your own pipeline (e.g. the identity when
  both scans already share scanner coordinates).
* **coord** is the same transform followed by the inverse of the reference
  image's own affine (``nibabel``'s ``affine``), so it lands directly on
  voxel *indices* of the :term:`reference image`. Pycortex can then look up "which
  voxel does this surface point fall into" without going through a
  physical-coordinate round trip for every lookup. This is the
  representation used for :doc:`mask <masks>` generation,
  :doc:`mappers <mapping>`, and other operations that need fast index
  lookups.

Both are stored together in the transform's ``matrices.xfm`` precisely so that neither
has to be recomputed from the other at lookup time: ``cortex.db.save_xfm``
derives whichever of the two you didn't supply from the reference image's
own affine, so going through pycortex's own save/load path keeps them
consistent automatically. The risk is only if you hand-edit the stored
``matrices.xfm`` JSON directly instead of going through ``save_xfm`` —
then it's possible to leave **coord** and **magnet** describing two
different alignments, which would silently misalign masks, flatmaps, and
the viewer for that transform without any error being raised.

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

For a runnable example that loads a transform's ``magnet`` affine and reference image, then uses the derived ``coord``-space mask to build a :class:`cortex.Volume`, see :ref:`sphx_glr_auto_examples_quickstart_plot_mask_and_transform.py`.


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

