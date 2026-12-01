Dataviews and datasets
======================

.. currentmodule:: cortex.dataset

A plain array of numbers has no anatomical meaning: pycortex can't tell
which brain it belongs to or where each value sits. So before plotting, you
wrap the array in a :term:`dataview` that adds:

* the **subject**, whose surfaces the data is shown on;
* for data in voxel space, the **transform** that lines the functional scan
  up with those surfaces (see :doc:`transforms`);
* display settings such as the colormap and its range.

Every plotting function takes these objects. Which class to use depends on
whether your data is still in voxel space or already has one value per
vertex; see :ref:`dataviews`. A :class:`Dataset` collects several
dataviews and saves them to an HDF5 file.

Quickstart
----------
Plotting functions also accept a ``(data, subject, xfmname)`` tuple, which they turn into a :class:`Volume`::

    import cortex
    import numpy as np
    cortex.webshow((np.random.randn(31, 100, 100), "S1", "fullhead"))

To create a dataset manually::

    ds = cortex.Dataset(name=(np.random.randn(31, 100, 100), "S1", "fullhead"))

To make a dataview and save it::

    dv = cortex.Volume(np.random.randn(31, 100, 100), "S1", "fullhead", cmap="RdBu_r", vmin=-3, vmax=3)
    ds = cortex.Dataset(name=dv)
    ds.save("test_data.hdf")

Loading data::

    ds = cortex.load("test_data.hdf")

If you already have a NIfTI file aligned to a transform in the filestore::

    dv = cortex.Volume("path/to/nifti_file.nii.gz", "S1", "fullhead")
    cortex.quickshow(dv)

.. _dataviews:

Dataviews
---------
The dataview classes come in a volume and a vertex version. Volume data is
still in the functional scan's voxel space, so it needs a transform; vertex
data already has one value per surface vertex.

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Volume data
     - Vertex data
   * - One value, colormapped
     - :class:`Volume`
     - :class:`Vertex`
   * - Two values, 2D colormap
     - :class:`Volume2D`
     - :class:`Vertex2D`
   * - Red, green, blue (and alpha)
     - :class:`VolumeRGB`
     - :class:`VertexRGB`

:class:`Volume` and :class:`Vertex` hold a single map or a time series.
All dataviews take these additional kwargs:

    * **cmap**: colormap name; see :doc:`colormaps`.
    * **vmin** / **vmax**: colormap minimum and maximums, same as in imshow.
    * **description**: A text description of the dataview. This is shown as a subheading in the WebGL viewer.
    * **priority**: Priority of this dataview when included with others in a :class:`Dataset`.
    * Other kwargs: Additional string-based attributes are saved here. For example, additional quickflat options can be specified here, to be automatically applied during the :func:`cortex.quickflat.make_figure` command. The WebGL viewer currently does not support any other view options.

In all following examples, **kwargs** contains these options.

Volume and Vertex
~~~~~~~~~~~~~~~~~
These are the basic dataviews. They have the following call signatures::

    vol = cortex.Volume(nparray, subject, xfmname, mask=None, **kwargs)
    vert = cortex.Vertex(nparray, subject, **kwargs)

In addition, there are two classmethods that allow you to define standard empty or random dataviews::

    empty = cortex.Volume.empty(subject, xfmname, **kwargs)
    rand = cortex.Volume.random(subject, xfmname, **kwargs)
    verts = cortex.Vertex.random(subject, **kwargs)

The :class:`Volume` and :class:`Vertex` objects support standard numpy operations. For example::

    vol = cortex.Volume.empty(subject, xfmname) + 1

:class:`Volume` also accepts masked data: a 1D array (or 2D ``(t, v)`` for a time series) holding only the voxels inside a mask. If the mask isn't saved in the filestore, pass it with the ``mask`` keyword argument. See :ref:`masked-data`.

See :ref:`sphx_glr_auto_examples_datasets_plot_volume.py`,
:ref:`sphx_glr_auto_examples_datasets_plot_vertex.py`, and
:ref:`sphx_glr_auto_examples_datasets_plot_volume_to_vertex.py` for runnable examples, and
:ref:`sphx_glr_auto_examples_datasets_plot_dataset_arithmetic.py` for the
numpy-style operations mentioned above. To turn volume data into vertex
data, see :doc:`mapping`.

RGB data
~~~~~~~~
If you have data which does not require colormapping, it is possible to directly plot them using an RGB dataview. The calling signature looks like this::

    rgb = cortex.VolumeRGB(red, green, blue, subject=None, xfmname=None, alpha=None, **kwargs)
    verts = cortex.VertexRGB(red, green, blue, subject=None, alpha=None, **kwargs)

You can provide either numpy arrays or :class:`Volume` objects for the red, green, blue, and alpha channels. If you provide :class:`Volume` objects, the subject and xfmname keywords must remain None. If you provide numpy arrays for red/green/blue, subject must not be None.

If you provided either numpy arrays or :class:`Volume` objects without vmin/vmax, the data will be normalized and cast to uint8 in order to display them. This means that the data will automatically be scaled between 0-255 and quantized. If your data is already normalized between 0 and 1, this will not occur.

See :ref:`sphx_glr_auto_examples_datasets_plot_volumeRGB.py` and
:ref:`sphx_glr_auto_examples_datasets_plot_vertexRGB.py` for runnable
examples, and :ref:`sphx_glr_auto_examples_datasets_plot_data_with_alpha.py`
for using the alpha channel to control transparency.

2D dataviews
~~~~~~~~~~~~
This helper class lets you specify a pair of :class:`Volume` (or :class:`Vertex`) objects to be jointly plotted using a 2D colormap, e.g. to show one variable as hue and a second as saturation/alpha. Both :func:`cortex.webgl.show` and :func:`cortex.quickflat.make_figure` support 2D dataviews. To declare a 2D dataview::

    dim1 = cortex.Volume.random(subject, xfmname)
    dim2 = cortex.Volume.random(subject, xfmname)
    twod = cortex.Volume2D(dim1, dim2, subject=None, xfmname=None, vmin2=None, vmax2=None, **kwargs)

There is a :class:`Vertex2D` counterpart with the same call signature for vertex data::

    vtwod = cortex.Vertex2D(vert1, vert2, subject=None, vmin2=None, vmax2=None, **kwargs)

See :ref:`sphx_glr_auto_examples_datasets_plot_volume2D.py` and
:ref:`sphx_glr_auto_examples_datasets_plot_vertex2D.py` for runnable
examples, and :doc:`colormaps` for how 2D colormaps themselves work.

Dataset
-------
Dataset objects hold a dictionary of named dataviews. Their main function is saving data to a standardized HDF5 file. With ``pack=True``, the subjects' surfaces, transforms, masks and overlays are copied from the :doc:`filestore <database>` into the file too, so it can be opened by someone without that subject in their own filestore.

In addition, Datasets provide data deduplication. This is especially important for the WebGL viewer, in order to reduce the amount of data transfer between server and client. Deduplication is accomplished using a SHA1 hash of the raw numpy data. This is not a foolproof method, but given the constraints of visualizing volumetric data, additional Numpy attributes do not need to be included in the hash.

To save data::

    import cortex
    ds = cortex.Dataset(rand=(np.random.randn(31, 100, 100), "S1", "fullhead"))
    ds.save("/tmp/dataset.hdf", pack=True)

The HDF5 file has the following structure (``/subjects`` only with ``pack=True``)::

    /subjects/
        s1/
            rois[1]          # single vlen string: the subject's whole overlays.svg, as XML
            transforms/
                xfm1/
                    xfm[4,4]
                    masks/
                        thin[z,y,x]
                        thick[z,y,x]
                        __sha1hash[z,y,x]
                xfm2/
                    xfm[4,4]
                    masks/
                        thin[z,y,x]
            surfaces
                fiducial
                    lh
                        pts[n,3]
                        polys[m,3]
                    rh
                        pts[n,3]
                        polys[m,3]
    /data/
        hash
            -> subject
            -> maskname
    /views
        name1[dataref, desc, cmap, vmin, vmax, state, attrs, xfmname]
        name2[dataref, desc, cmap, vmin, vmax, state, attrs, xfmname]