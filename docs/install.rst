Installation
============

Pycortex supports Python 3.10 to 3.14.

Necessities
-------------------

To install the stable release version of pycortex, do the following::

    # First, install some required dependencies
    pip install -U setuptools wheel numpy cython
    # Install the latest release of pycortex from pip
    pip install -U pycortex


If you wish to install the development version of pycortex, you can install it directly from Github.
To do so, replace the second install line above with the following::

    # Install development version of pycortex from github
    pip install -U git+https://github.com/gallantlab/pycortex.git


Demo
----
To test if your install went well, you can run the pycortex demo.
Pycortex is best used with IPython_
If you do not already have IPython, you can install it by running::

    pip install ipython

To run the pycortex demo, using IPython, run::

    $ ipython
    In [1]: import cortex
    In [2]: cortex.webshow(cortex.Volume.random("S1", "fullhead"))

If everything went well, this should pop up a web browser window with a demo subject.

For an explanation of what ``Volume``, ``webshow``, and the ``"fullhead"`` transform name mean, and where to go next, see :doc:`overview`.

.. _IPython: http://www.ipython.org/

.. _install-config:

Basic configuration
-------------------
On first import, pycortex creates a configuration file in your user directory, which allows you to specify additional options, including the location of the :doc:`filestore <database>` that holds your subjects. In Linux, this user configuration file is located in :file:`~/.config/pycortex/options.cfg`.
You can check the location of the config file, and of the filestore it
points to, by running::

    import cortex
    cortex.options.usercfg
    cortex.database.default_filestore

If you want to move the filestore, you need to update the config file::

   [basic]
   filestore=/abs/path/to/filestore

Optional dependencies
---------------------
Pycortex itself is pure Python, but some features call external tools. You
only need the ones for the features you use:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Tool
     - Needed for
   * - Inkscape_
     - ROI, sulcus and cutout layers on static flatmaps (:doc:`quickflat`),
       and drawing ROIs (:doc:`rois`)
   * - FreeSurfer_
     - Segmentation (:doc:`segmentation_guide`), importing FreeSurfer
       subjects (``cortex.freesurfer.import_subj``), automatic and manual
       alignment (:doc:`align`), flattening hand-cut surfaces with
       ``mris_flatten`` (:doc:`flattening`), and mapping data to fsaverage
   * - FSL_
     - FSL-based alignment (``cortex.align.automatic_fsl``, ``autotweak``),
       MNI transforms (``cortex.mni``), and the ``brainmask`` and
       ``whitematter`` anatomicals
   * - Blender_
     - Cutting surfaces by hand (:doc:`flattening`)
   * - autoflatten, via ``pip install "pycortex[autoflatten]"``
     - Automatic flattening when importing a subject (:doc:`flattening`)
   * - Playwright, via ``pip install "pycortex[headless]"``
     - Rendering viewer images without opening a browser
       (``headless=True``; see :doc:`webgl`)
   * - SLIM, meshlab
     - A fast alternative flattening method (SLIM), and viewing
       intermediate meshes (meshlab)

If pycortex can't find an installed tool, see :ref:`install-troubleshooting`.

.. _Inkscape: https://inkscape.org/
.. _FreeSurfer: https://surfer.nmr.mgh.harvard.edu/
.. _FSL: https://fsl.fmrib.ox.ac.uk/fsl/
.. _Blender: https://www.blender.org/


.. _install-troubleshooting:

Troubleshooting
----------------

Most install problems people actually hit are one of these:

* ``pip install`` or ``import cortex`` failing — check your Python
  version (3.10 to 3.14 is supported). On 3.9 and older,
  ``import cortex.webgl`` fails. On 3.15, ``pip install`` currently fails
  because ``h5py`` and ``numexpr`` have no 3.15 wheels yet, so pip tries
  to compile them from source (``h5py`` needs the HDF5 C library).
* ``KeyError: 'SUBJECTS_DIR'`` (or a FreeSurfer command failing oddly) —
  FreeSurfer-backed functions like :doc:`segmentation_guide`'s
  ``cortex.segment.edit_segmentation`` and :doc:`align`'s
  ``cortex.align.manual``/``automatic`` read the ``$SUBJECTS_DIR``
  environment variable directly (the same variable FreeSurfer itself
  uses); if it isn't exported in the shell you launched Python from,
  these fail. Set it the same way you would for any FreeSurfer command
  (``export SUBJECTS_DIR=/path/to/freesurfer/subjects``) before starting
  Python/IPython.
* ``bbregister``/``mri_coreg``/``freeview``/``lta_convert``/``flirt`` not
  found — these are FreeSurfer and FSL commands, not pycortex code; make
  sure both are installed and on your ``PATH`` (``which bbregister``,
  ``which flirt``) in the same shell you launch Python from.
* FSL commands found, but automatic alignment (``cortex.align.automatic_fsl``
  / ``autotweak``) still fails — if FSL was installed via NeuroDebian,
  its binaries may be named e.g. ``fsl5.0-flirt`` instead of ``flirt``.
  Set ``fsl_prefix`` in your ``options.cfg``'s ``[basic]`` section (e.g.
  ``fsl_prefix = fsl5.0-``) to match.
* Inkscape/Blender/SLIM/meshlab "not found" even though they're
  installed — pycortex looks for these under the plain command names
  (``inkscape``, ``blender``) by default, configurable in
  ``options.cfg``'s ``[dependency_paths]`` section. On macOS in
  particular, these are usually not on ``PATH`` by default and need the
  full path to the app's binary, e.g.
  ``blender = /Applications/Blender/blender.app/Contents/MacOS/blender``.
* Data/subject not showing up in ``cortex.db`` — usually means it's in a
  different filestore than the one pycortex is currently pointed at;
  check and change its location as in :ref:`install-config`.
