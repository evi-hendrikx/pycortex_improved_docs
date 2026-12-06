The filestore
=============

Pycortex keeps everything it knows about a subject (surfaces,
:doc:`transforms <transforms>`, :doc:`masks <masks>`, ROI/sulcus overlays
and caches) in its own **filestore**, one directory per subject. Most of
these files are pycortex-specific and have no place in FreeSurfer's
``SUBJECTS_DIR``. Keeping them in one subject-keyed layout lets any
function find e.g. "the fullhead transform for S1" by name.

This page documents that layout. If you just want to know *which*
page to read for a given task, see :ref:`which-page`.

By default, the filestore is in ``INSTALL_DATA/share/pycortex/db``; set
another location in your ``options.cfg`` file. To find it::

    import cortex
    cortex.database.default_filestore

Example filestore entry
-----------------------

Here is an example entry into the filestore...

.. code-block:: shell

    filestore/db
    └── S1
        ├── anatomicals
        │   ├── aseg.nii.gz
        │   ├── raw.nii.gz
        │   └── raw_wm.nii.gz
        ├── cache
        │   ├── flatmask_1024.npz
        │   ├── flatpixel_fullhead_1024_nearest_l32.npz
        │   ├── flatverts_1024.npz
        │   └── fullhead_linenn.npz
        ├── overlays.svg
        ├── surface-info
        │   ├── bumpy_flatmap.npz
        │   ├── curvature.npz
        │   ├── distortion[dist_type=areal].npz
        │   ├── distortion[dist_type=metric].npz
        │   ├── equivolume_areas.npz
        │   ├── sulcaldepth.npz
        │   └── thickness.npz
        ├── surfaces
        │   ├── flat_lh.gii
        │   ├── flat_rh.gii
        │   ├── inflated_lh.gii
        │   ├── inflated_rh.gii
        │   ├── pia_lh.gii
        │   ├── pia_rh.gii
        │   ├── wm_lh.gii
        │   └── wm_rh.gii
        ├── transforms
        │   ├── fullhead
        │   │   ├── mask_thick.nii.gz
        │   │   ├── matrices.xfm
        │   │   └── reference.nii.gz
        │   └── retinotopy
        │       ├── matrices.xfm
        │       └── reference.nii.gz
        └── views

.. _minimal-filestore-contents:

Minimum contents for a usable subject
--------------------------------------

Most of what's documented below (the cache, ``overlays.svg``, surface
info, views) is optional or generated on demand — you don't need any of
it to get a subject working. What a subject actually needs before you
can plot data on their surface is just:

* **Surfaces**, for both hemispheres, all sharing the same vertices (see
  :ref:`database-surfaces`):

  * ``fiducial``, or the ``wm`` and ``pia`` surfaces it is computed from.
    Line-sampling mappers and the ``cortical`` mask need ``wm`` and ``pia``
    themselves.
  * ``inflated`` for the interactive WebGL viewer.
  * ``flat`` only if you want flatmaps. Without it, pycortex works fine for
    3D visualization; there is no error at import time, just a failure the
    moment something tries to flatten.

* **A transform**: at least one :doc:`transform <transforms>` — one per
  functional dataset you intend to align and plot, not one per subject.

To produce these files, see :doc:`importing_other_software`.


.. _database-access:

Browsing the filestore from Python
----------------------------------

``cortex.db`` is the Python interface to the filestore. Each kind of data has a
``get_*`` function::

    import cortex
    pts, polys = cortex.db.get_surf('S1', 'fiducial', merge=True)
    xfm = cortex.db.get_xfm('S1', 'fullhead')            # a cortex.xfm.Transform
    mask = cortex.db.get_mask('S1', 'fullhead', 'thick')  # boolean (z, y, x) array
    curv = cortex.db.get_surfinfo('S1', 'curvature')      # a cortex.Vertex

``get_surf`` returns ``(left, right)``, each a ``(pts, polys)`` pair, for
both hemispheres. With ``merge=True`` the hemispheres are stacked **left,
then right** into one ``(pts, polys)``, with the right hemisphere's polygon
indices shifted to match; with ``hemisphere='lh'`` or ``'rh'`` only that
hemisphere's ``(pts, polys)`` is returned.

See :doc:`transforms`, :doc:`masks` and :ref:`database-surfinfo` for
what each of these returns.

The same data can be browsed through attributes, which supports tab
completion in ipython_::

    In [1]: cortex.db
    Out[1]:
    Pycortex database
      Subjects:
       S1

    In [2]: cortex.db.S1.surfaces
    Out[2]: Surfaces: [flat, wm, pia, inflated]

    In [3]: left, right = cortex.db.S1.surfaces.inflated.get()

    In [4]: cortex.db.S1.transforms
    Out[4]:
    Available transforms for S1:
    fullhead
    retinotopy

    In [5]: cortex.db.S1.transforms.fullhead
    Out[5]: Types: coord, magnet

    In [6]: cortex.db.S1.transforms.fullhead.coord.xfm   # the 4x4 matrix
    In [7]: cortex.db.S1.transforms.fullhead.masks['thick']

Attribute access only works for names that are valid Python identifiers,
so a subject called ``S1-test`` cannot be reached as ``cortex.db.S1-test``.
Every level also supports item access, which works for any name::

    cortex.db['S1-test'].surfaces['flat'].get()
    cortex.db['S1-test'].transforms['fullhead']['coord'].xfm

You can also test for a subject with ``'S1-test' in cortex.db`` and iterate
over the subject names with ``for subject in cortex.db``.


Anatomical scans
----------------

``anatomicals/raw.nii.gz`` is the subject's T1-weighted anatomical scan
(``import_subj`` copies it from FreeSurfer's ``mri/T1.mgz``). It isn't
needed to plot data, but FSL-based alignment (``cortex.align.automatic_fsl``,
``autotweak``), MNI transforms and some volume utilities read it. Other
anatomical volumes (``brainmask``, ``whitematter``, …) are generated from it
on demand by ``cortex.db.get_anat`` and saved next to it.


Cache
-----

``cache/`` holds files pycortex generates on demand and can always
regenerate: volume-to-surface mappers, flatmap pixel maps, compressed
surfaces for the WebGL viewer, and more. They are safe to delete. Most
functions take ``recache=True`` to rebuild what they use, and
``cortex.db.clear_cache(subject)`` deletes them all. The ``cache`` option
in ``options.cfg`` moves caches out of the filestore, e.g. to fast local
storage. The flatmap and mapper caches have their own rules for when they
are rebuilt; see the caching notes in :doc:`quickflat` and :doc:`mapping`.


.. _database-surfaces:

Surfaces
--------

Surfaces are triangular meshes, one file per surface type and hemisphere,
stored in ``surfaces/`` as ``{type}_{hemi}.gii`` (``hemi`` is ``lh`` or
``rh``). GIFTI is what pycortex's importers write; ``.npz`` (keys ``pts``
and ``polys``), ``.vtk``, ``.off`` and ``.stl`` files are read too. The
types pycortex uses are:

* ``wm`` and ``pia``: the white matter and pial boundaries of the cortical
  sheet.
* ``fiducial``: the :term:`undistorted surface <fiducial surface>` in
  anatomical space. If there is no ``fiducial`` file, ``get_surf`` returns
  the average of ``wm`` and ``pia``.
* ``inflated``: the :term:`smoothed-out surface <inflated surface>` used
  by the WebGL viewer.
* ``flat``: the :term:`cut and flattened surface <flat surface / flatmap>`.

All surface types of a hemisphere must have the same vertices in the same
order: vertex *i* of the flat surface is vertex *i* of the fiducial
surface. This correspondence is what lets data mapped onto one surface be
shown on all the others. FreeSurfer surfaces have it, but pycortex does not
check it, and mismatched surfaces break in unexpected ways.

See :doc:`importing_other_software` for adding surfaces and
:doc:`flattening` for making the flat one.


.. _database-transforms:

Transforms
----------

``transforms/`` holds one subdirectory per transform; see
:doc:`transforms`.


.. _database-surfinfo:

Surface info
------------

``surface-info/`` holds per-vertex measures of the surfaces, one ``.npz``
file each: curvature, sulcal depth and thickness (imported from FreeSurfer,
see :ref:`database-freesurfer-imported-files`), and maps pycortex computes on
demand, such as flatmap distortion and Tissot's indicatrix. Load them with
``cortex.db.get_surfinfo(subject, type)``, which returns a
:class:`cortex.Vertex`, or the ``.npz`` file itself for the few that don't
hold one value per vertex. Maps computed from the flatmap are deleted when
a new flatmap is imported, and regenerated when next needed.


Views
-----

``views/`` holds saved WebGL camera views, one JSON file per name. See
:doc:`webgl` for saving and restoring them, and
:doc:`features/camera_views_animations` for the default views and
animations.


.. _database-overlays:

``overlays.svg``
----------------

``overlays.svg`` holds the subject's ROIs and sulci, drawn on the flatmap;
see :doc:`rois` for its layers and how to edit it. Older subjects may have
a ``rois.svg`` instead, which is converted to ``overlays.svg`` on first
use.


.. _ipython: http://ipython.org/
