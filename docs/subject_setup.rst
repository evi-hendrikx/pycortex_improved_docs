Setting up subjects
===================

Pycortex needs a triangular mesh of each subject's cortical surface before
it can put any functional data on a flatmap or in the WebGL viewer. The
mesh is derived from a segmentation of the subject's own anatomical MRI,
identifying the boundary between white matter and gray matter, and between
gray matter and dura/CSF.
This is done per-subject, not with a generic template (e.g. ``fsaverage``),
because individual cortical folding patterns vary substantially between
people; averaging surfaces across subjects would blur exactly the
fine-grained spatial detail pixel-wise sampling (:doc:`overview`) is
designed to preserve. The inflated and flat surfaces are deformations of
this :term:`fiducial surface` that keep its vertices (see
:ref:`database-surfaces`).

If you already have surfaces from FreeSurfer, fMRIPrep, HCP or another
tool, start at :doc:`importing_other_software`. Building a subject from
scratch has these phases. Steps 1–3 are needed to show volume data on a
flatmap; step 4 is optional.

**1. Segmentation (required)**

FreeSurfer automatically finds the white matter and gray matter in the anatomical scan and builds the surfaces. It is good but not perfect, so you will need to check its results and correct the surfaces. See :doc:`segmentation_guide`.

Once the segmentation is done, import the subject into pycortex with ``cortex.freesurfer.import_subj``. See :ref:`database-freesurfer-import`. 
Currently, by default this also does step 3 for you: it cuts and flattens the surfaces with autoflatten (if installed; see :doc:`flattening`), which takes 15-30 minutes. Pass ``autoflatten=False`` to skip it and flatten later or by hand.


**2. Aligning functional data (required for volume data)**

Compute a transform from each functional scan to the anatomy with :doc:`align`. Data that is already on the surface (``cortex.Vertex``) does not need one. See :doc:`transforms` for what a transform stores and :doc:`masks` for selecting the voxels near the cortex.


**3. Cutting and flattening (required for flatmaps)**

The surface is cut open and flattened, either automatically or by hand in Blender. If ``import_subj`` already flattened the subject in step 1, this step is done; otherwise, it can be done before or after step 2. See :doc:`flattening`.


**4. Labeling ROIs (optional)**

Draw regions of interest on the flatmap, usually guided by functional data shown on it, such as localizer contrasts or retinotopic maps. See :doc:`rois`.
