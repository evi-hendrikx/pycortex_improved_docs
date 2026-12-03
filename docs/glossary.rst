Core concepts
=============

Short definitions of terms used throughout the pycortex docs without
re-explaining them every time. If you're new to pycortex, read
:doc:`overview` first — it introduces most of these in context. Each entry
below links to the page that explains it in full.

.. glossary::

    subject
        A unique identifier (a string, e.g. ``"S1"``) for one person/brain in
        the pycortex :term:`filestore`. Every surface, transform, mask, and
        overlay in the filestore is filed under a subject name. See
        :doc:`database`.

    filestore
        The directory tree pycortex uses to store everything it knows about
        every subject — surfaces, transforms, caches, masks, overlays.
        Pycortex keeps its own filestore rather than reading a FreeSurfer
        ``SUBJECTS_DIR`` directly, because it needs several derived,
        pycortex-specific artifacts (flattened surfaces, caches, ROI
        overlays, masks) alongside the anatomical surfaces, and those don't
        belong inside FreeSurfer's own directory layout. ``cortex.db`` (from
        the ``cortex.database`` module) is the Python interface to it. See
        :doc:`database`.

    fiducial surface
        The triangular mesh representing the boundary halfway between white
        and gray matter, reconstructed from a segmented anatomical scan
        (traditionally via `marching cubes
        <https://en.wikipedia.org/wiki/Marching_cubes>`_ on the segmentation,
        though pycortex's current pipeline gets it from FreeSurfer's own
        surface reconstruction). It's the "ground truth" undistorted
        geometry that every other surface (inflated, flat) is derived from
        and must share a vertex count with. See :doc:`subject_setup`.

    inflated surface
        The fiducial surface with sulci and gyri smoothed out into a
        rounder shape, so that activity buried in folds becomes visible
        without cutting the surface. See :doc:`overview`.

    flat surface / flatmap
        The fiducial surface cut along a small number of anatomical seams
        and mathematically relaxed until it lies flat in 2D, so the entire
        cortex can be viewed at once with minimal size distortion. "Flatmap"
        also refers to the rendered image or view of data on this surface
        (e.g. what :func:`cortex.quickflat.make_figure` produces). See
        :doc:`flattening`.

    transform
        The affine matrix that maps coordinates from a subject's fiducial
        surface space into the voxel space of one particular functional
        (EPI) scan. A subject can have several transforms (one per
        functional session/geometry, identified by its
        :term:`transform name`), because a new functional scan is rarely
        acquired in exactly the same position as the last one. Abbreviated ``xfm`` in function
        and file names (``save_xfm``, ``matrices.xfm``). See
        :doc:`transforms` and :doc:`align`.

    transform name
        The name identifying one particular :term:`transform` for a subject
        (e.g. ``"fullhead"``), distinct from the subject name itself. Passed
        as ``xfmname`` alongside ``subject`` to most pycortex functions that
        need to know which functional geometry the data lives in.

    magnet / coord
        The two forms in which every :term:`transform` is stored. ``magnet``
        maps anatomical coordinates to the functional scan's scanner (world)
        coordinates, in millimetres; ``coord`` maps them straight to voxel
        indices of the :term:`reference image`. Either can be derived from
        the other with the reference image's affine. See :doc:`transforms`.

    reference image
        The functional volume a :term:`transform` was computed against,
        usually the temporal mean of a run. It defines the voxel grid that
        :class:`cortex.Volume` data and :term:`masks <mask>` must match, and
        is stored with the transform. See :doc:`transforms` and :doc:`align`.

    mask
        A boolean array selecting which voxels of a functional volume count
        as "cortex" for a given subject/transform pair, used to reduce a
        full 3D/4D functional volume down to the much smaller set of voxels
        near the cortical surface. pycortex ships five named mask types
        (``'nearest'``, ``'thin'``, ``'cortical'``, ``'line_nearest'``,
        ``'thick'``), trading off how close a voxel must be to the surface
        to count. See :doc:`masks`.

    mapper
        A precomputed sparse matrix, for one subject and :term:`transform`,
        that turns a ``Volume`` into a ``Vertex`` by combining voxel values
        onto each vertex. Not needed to plot volume data, which uses
        :term:`pixel-wise sampling` instead. See :doc:`mapping`.

    pixel-wise sampling
        Pycortex's method of mapping functional volume data onto the
        screen: instead of the more traditional two-step process (sample
        the volume at each mesh *vertex*, then interpolate between vertices
        to fill in screen pixels), pycortex samples directly from the
        volume into each output pixel in a single pass. This avoids
        compounding interpolation error and produces much higher-fidelity
        images, especially for densely-sampled or high-resolution
        functional data (Gao et al., 2015 — see :doc:`overview`).

    dataview
        The object every plotting function takes: your data wrapped together
        with its subject, (for volume data) its :term:`transform name`, and
        display settings such as the colormap. :term:`Volume` and
        :term:`Vertex` are the basic dataviews; ``Volume2D``/``Vertex2D``
        and ``VolumeRGB``/``VertexRGB`` are the 2D-colormap and RGB
        variants. See :doc:`dataset`.

    Volume
        A :class:`cortex.Volume` :term:`dataview`: functional data still
        indexed in 3D/4D voxel space, paired with a subject, a
        :term:`transform name`, and colormap settings. Use a ``Volume`` when
        your data lives on a voxel grid (the common case for raw or
        lightly-processed fMRI data).

    Vertex
        A :class:`cortex.Vertex` :term:`dataview`: functional data already indexed
        per-vertex on the cortical surface mesh rather than per-voxel. Use
        a ``Vertex`` when your data was computed on the surface already
        (e.g. after mapping a ``Volume`` with ``Volume.map`` or a
        :doc:`mapper <mapping>`, or from surface-based analyses), skipping
        the volume-to-surface sampling step entirely.

    Dataset
        A :class:`cortex.Dataset`: a named collection of
        :term:`dataviews <dataview>` bundled together and saved to a single
        ``.hdf`` file, so a full set of results can be loaded and shared as
        one object.

    overlays.svg
        The per-subject SVG file, drawn on top of the flatmap and edited in
        Inkscape, that holds the subject's ROIs (named closed paths), sulci
        and :term:`cutouts <cutout>`. Because it is stored per subject rather
        than per functional dataset, one ROI drawing applies to every dataset
        for that subject. See :doc:`rois`.

    cutout
        A region drawn in the ``cutouts`` layer of :term:`overlays.svg`, used
        to clip a flatmap to just that part of the cortex (the ``cutout``
        argument of :func:`cortex.quickflat.make_figure`). See
        :doc:`quickflat`.

    dropout
        Loss of EPI (functional) signal in a region, typically near air/
        tissue boundaries (e.g. orbitofrontal cortex, temporal poles). See
        :func:`cortex.utils.get_dropout`, which builds a ``Volume``
        highlighting these low-signal regions so they can be flagged on a
        flatmap rather than mistaken for a real absence of activity.
