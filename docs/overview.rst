Overview: what pycortex is for
===============================

Start here: what pycortex is for and how data flows through it.
To find the right page for whatever you're trying to do, see
:ref:`which-page`. If a term below is unfamiliar, check the :doc:`glossary`.

The end goal: an interactive viewer, that can switch from folded, to inflated and flat surfaces
and that can display your data, ROIs and other anatomical data. Two
independent values per vertex can be shown separately with a 1D
colormap, or combined into one flatmap with a 2D colormap (see
:doc:`colormaps`) (example below).

.. image:: flatmap_comparison.gif
   :width: 90%
   :align: center


Why Pycortex?
------------------------------------

FMRI data is a 3D grid of voxels, changing over time. Scrolling through 2D
slices makes it hard to build a mental map of activity across the whole,
deeply folded cortex, and "glass brain" projections that show everything
at once throw away exactly the location information you need to say
where on the cortex something happened. Rendering the data on a 3D surface mesh helps, 
but the usual approach can blur or misplace detail wherever the mesh's vertices happen 
to be sparse.
Pycortex instead uses **pixel-wise sampling** for a visibly crisper, more
faithful image.

Morphing live between the folded, inflated and flattened views of the
same surface lets you see the whole cortex at once while keeping track of
where on the folded brain a flatmap feature lives.

This reasoning is laid out in more technical depth in
the :ref:`pycortex paper <citation>`.


A quick overview of the data flow
---------------------------------

Pycortex treats functional data as a plain array with no built-in
anatomical meaning. A :term:`transform` records how one scan's voxel grid
lines up with a subject's cortical surface. Optionally, a :term:`mask`
(see :doc:`masks`) narrows the array to voxels near the cortex without
modifying the data. Phase 1 puts this mapping in place; Phase 2 uses it to
display your data.


**Phase 1: one-time setup, per subject**

Get a subject's surfaces and at least one transform (from the anatomy to a
functional scan) into the :term:`filestore`, in the layout
:doc:`filestore <database>` page describes (minimal example:
:ref:`minimal-filestore-contents`).

How you get there depends on what you already have; see
:doc:`importing_other_software` for FreeSurfer, fMRIPrep, HCP, fsaverage,
AFNI, BrainVoyager and other tools. To set up a subject from scratch, see
:doc:`subject_setup`.


**Phase 2: every time you have data to look at (this is most of what
pycortex does)**

.. code-block:: text

    functional data (a voxel array, optionally masked)
            │  Wrap it in a dataview with the subject and
            │  transform name (vertex data: subject only)
            ▼
    cortex.Volume  or  cortex.Vertex  (dataviews)
            │  (VolumeRGB / Volume2D and their Vertex counterparts, for
            │  precomputed colors or two or three jointly-colormapped quantities)
            │
            ├──► cortex.quickshow  (= quickflat.make_figure; also make_png / make_svg)
            │        -> static flatmap image, with optional layers:
            │           ROI outlines & labels, sulci, curvature shading,
            │           dropout hatching, colorbar, cutouts — see
            │           :doc:`rois` and :doc:`colormaps`
            │
            └──► cortex.webshow  (= webgl.show; also webgl.make_static)
                     -> interactive WebGL viewer in a browser: drag between
                        folded/inflated/flattened, switch datasets and
                        colormaps live, save/restore viewpoints, play
                        back time-series data — see :doc:`webgl`

For the steps with code, see :doc:`plotting`. For a single script that
runs this whole diagram using only the bundled ``S1`` subject, see
:ref:`sphx_glr_auto_examples_quickstart_plot_pipeline_overview.py`.

**Phase 3: have fun exploring!**

Once the basics work, the Features section of the sidebar collects
optional extras and the example gallery. Recently added features include:

* :doc:`features/camera_views_animations` — jump to standard or saved
  camera views, and build keyframe animations rendered frame by frame.
* :doc:`features/bumpy_flatmap` — give the flatmap shaded relief, so the
  folding stays readable after unfolding.

:doc:`auto_examples/index` has plenty more — most examples are short and
meant to be copied and adapted directly rather than read end to end.