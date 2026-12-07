"""
======================
Import fmriprep output
======================

``cortex.fmriprep.import_subj`` copies fMRIPrep's GIFTI surfaces, ``T1w`` and
``aseg`` into the pycortex filestore. It reads the ``<source_dir>/fmriprep``
and ``<source_dir>/freesurfer`` subfolders (the default layout before
fMRIPrep 21.0) and does not create flat surfaces. For current fMRIPrep output,
import the FreeSurfer subject directory with ``cortex.freesurfer.import_subj``
instead (see :ref:`import-fmriprep`).

.. note::
   fMRIPrep < 1.2.0 used a different file naming scheme
   (``sub-01_T1w_preproc.nii.gz``). Pass ``old_fmriprep=True`` for that output.

`cortex.fmriprep` cannot currently handle multiple datasets with the same
subject IDs unless you pass ``dataset`` (see
https://github.com/gallantlab/pycortex/issues/304).
"""

import cortex
from cortex import fmriprep
from os import path as op

# Directory that contains the ``fmriprep`` and ``freesurfer`` subfolders
source_directory = '/path/to/derivatives'
# fmriprep subject name (without "sub-")
subject_id = '01'

fmriprep.import_subj(subject_id, source_directory)

# The imported T1w is the subject's raw anatomical, so the built-in
# "identity" transform maps it onto the surfaces
anat_nifti = 'fmriprep/sub-01/anat/sub-01_desc-preproc_T1w.nii.gz'
t1_image_path = op.join(source_directory, anat_nifti)
t1w_volume = cortex.Volume(t1_image_path, subject_id, 'identity')

# No flat surfaces were imported, so view the result in the 3D viewer
ds = cortex.Dataset(t1w=t1w_volume)
cortex.webshow(ds)
