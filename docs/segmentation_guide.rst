====================
Surface segmentation
====================

This is step 1 of :doc:`subject_setup`. If you already have surfaces from
FreeSurfer, fMRIPrep, HCP or another tool, skip this page and see
:doc:`importing_other_software`.

Pycortex does not segment anatomical scans itself. It uses FreeSurfer_,
which segments the scan and builds the white matter and pial surfaces
automatically, though usually not perfectly, so you check and correct them
by hand. Pycortex takes over afterwards: importing the result into the
:doc:`filestore <database>` and :doc:`cutting and flattening <flattening>`
the surface.

.. _FreeSurfer: http://surfer.nmr.mgh.harvard.edu/


1. Set up FreeSurfer
--------------------

Load FreeSurfer in your shell, and set ``SUBJECTS_DIR`` to the directory
where FreeSurfer should keep its subjects:

.. code-block:: shell

    source /path/to/freesurfer/SetUpFreeSurfer.sh
    export SUBJECTS_DIR=/path/to/freesurfer/subjects

Pycortex's FreeSurfer functions read ``SUBJECTS_DIR`` too, so start Python
from this same shell (see :ref:`install-troubleshooting`).


2. Import the anatomical scan
-----------------------------

Use your best T1-weighted scan (for a multi-echo MPRAGE, the RMS
combination of the echoes). If the DICOM files are packed in a ``.tar``
archive, unpack them first with ``tar xvf filename.tar``.

Create the FreeSurfer subject from either the first DICOM file of the
series (FreeSurfer finds the rest) or a NIfTI/MGZ file:

.. code-block:: shell

    recon-all -i /path/to/dicoms/000000-01-1.dcm -s Subject
    # or
    recon-all -i /path/to/anatomy/Subject_T1.nii.gz -s Subject

``-s Subject`` names the subject, and its folder in ``SUBJECTS_DIR``.


3. Autorecon1: strip the skull
------------------------------

Autorecon1 motion corrects and conforms the scan, normalizes it, computes
the Talairach transform and strips the skull. It takes about 30-40 minutes:

.. code-block:: shell

    recon-all -autorecon1 -s Subject

Then check that no large pieces of eye or skull were left behind. Small
leftovers can usually stay, since autorecon2 finds the brain surfaces
accurately anyway. At this stage the skull-stripped ``brainmask.mgz`` is the
only result to check; open it over the unstripped ``T1.mgz``:

.. code-block:: shell

    freeview -v $SUBJECTS_DIR/Subject/mri/T1.mgz $SUBJECTS_DIR/Subject/mri/brainmask.mgz

Delete leftover tissue from ``brainmask.mgz`` with FreeView's voxel-editing
tools (see FreeView's own documentation), save, and go on to autorecon2,
which starts from your edited brainmask.


4. Autorecon2: build the surfaces and fix the white matter
----------------------------------------------------------

Autorecon2 builds the white matter and pial surfaces. It takes several
hours:

.. code-block:: shell

    recon-all -autorecon2 -s Subject

The surfaces are not completely accurate yet, and correcting them is the
most time-consuming part of segmentation. To review and edit, open the
subject in FreeView::

    import cortex
    cortex.segment.edit_segmentation('Subject')

This loads the subject's ``aseg.mgz``, ``brainmask.mgz`` and ``wm.mgz``
volumes with the white matter (``smoothwm``, yellow) and pial (blue)
surface outlines. After you close FreeView, it prints the command that
regenerates the surfaces from your edits.
(``cortex.segment.fix_wm`` and ``fix_pia``, which used Mayavi and tkmedit,
are deprecated in favor of ``edit_segmentation``.)

Start with the white matter surface. In ``wm.mgz``:

* delete voxels that the white matter outline takes in but shouldn't, such
  as gray matter or leftover eye or skull;
* add voxels where there is white matter that the outline leaves out.

Save, close FreeView, and regenerate the surfaces with
``run_freesurfer_recon('Subject', 'wm')``, which takes about 4 hours (it
asks you to confirm before it starts).
Then look over the new surface again: new spikes can appear in unexpected
places, so expect three or four rounds, and more while you are learning.


5. Fix the pial surface
-----------------------

Once the white matter surface looks right, check the pial surface. Where it
takes in tissue that isn't cortex (dura, skull, blood vessels), open the
subject again with ``edit_segmentation``, delete those voxels from
``brainmask.mgz``, save, and regenerate the pial surface::

    cortex.segment.run_freesurfer_recon('Subject', 'pia')

This runs ``recon-all -autorecon-pial``. As with the white matter, check the
result and repeat if needed.


6. Autorecon3: finish the reconstruction
----------------------------------------

When both surfaces look right, run the last stage of FreeSurfer's
reconstruction (spherical registration, cortical parcellation and
statistics)::

    cortex.segment.run_freesurfer_recon('Subject', '3')

or ``recon-all -autorecon3 -s Subject`` from the shell.


7. Import into pycortex
-----------------------

The FreeSurfer subject is now ready. Import it into the pycortex
:doc:`filestore <database>`::

    import cortex
    cortex.freesurfer.import_subj('Subject')

This copies the surfaces and anatomicals and, by default, flattens the
surfaces automatically; see :ref:`database-freesurfer-import` and
:doc:`flattening`. The next step of :doc:`subject_setup` is :doc:`align`.
