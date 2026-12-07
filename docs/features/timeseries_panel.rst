Timeseries panel
================

In the :doc:`/webgl`, the **timeseries** panel plots the timecourse of the
voxel or vertex you click, for every 4D ``Volume`` or 2D ``Vertex`` in the
viewer. Clicking or dragging along the plot moves the brain to that
timepoint. It works in dynamic viewers from ``cortex.webshow``, not in
static ones.

.. Made by make_timeseries_panel_gif.py in this directory.

.. image:: timeseries_panel.gif
   :width: 90%
   :align: center
   :alt: The viewer with the timeseries panel open below a flatmap of the
         encoding-model example. Clicking a voxel plots its predicted and
         actual timecourse with a stimulus as reference; dragging along the
         plot moves the brain through time, and clicking a voxel tuned to the
         other stimulus replots the panel.


Using it
~~~~~~~~

1. Open a viewer with at least one timeseries, e.g.
   ``cortex.webshow({"bold": cortex.Volume(data, "S1", "fullhead")})`` with
   ``data`` of shape ``(t, z, y, x)``.
2. Open **Open Controls > movie > timeseries**. The panel opens below the
   brain.
3. Click a point on the brain. The panel plots its timecourse, and
   follows every later click.
4. Click or drag along the plot to move the brain to that timepoint; the
   frame slider and playback follow.

The viewer can show a 3D map, such as model performance, while the panel
plots timecourses from the 4D datasets next to it: the **movie** folder
appears as soon as any dataview in the viewer has a time axis.

RGB data
^^^^^^^^

For a ``VolumeRGB`` or ``VertexRGB`` the panel plots the red, green and
blue channels as separate traces, each with its own checkbox and color,
above a strip showing the blended color painted on the brain at each
timepoint.


Options
~~~~~~~

All are in the panel.

=========================  ====================================================
Option                     Effect
=========================  ====================================================
Trace checkboxes           One group per 4D dataset; the active one starts
                           checked. Every checked dataset is plotted.
Color pickers              Change a trace's color.
**raw** / **z-scored**     Plot the values as they are, or z-score each
                           trace so traces on different scales overlap.
Reference traces           1D arrays passed to ``webshow`` (see below).
                           Start unchecked.
=========================  ====================================================

Reference traces
^^^^^^^^^^^^^^^^

Plain 1D numeric arrays in the dict passed to ``cortex.webshow`` are not
shown on the brain. They appear in the panel instead, to plot against the
data, e.g. the regressors of a design matrix::

    cortex.webshow({
        "R2": cortex.Volume(r2, "S1", "fullhead"),             # 3D map
        "actual": cortex.Volume(actual, "S1", "fullhead"),     # (t, z, y, x)
        "predicted": cortex.Volume(predicted, "S1", "fullhead"),
        "stimulus 1": stim1,                                   # (t,)
    })


See also
~~~~~~~~

* :ref:`sphx_glr_auto_examples_timeseries_encoding_model_timeseries.py`:
  actual and predicted responses next to a model-performance map.
* :ref:`sphx_glr_auto_examples_timeseries_rgb_timeseries.py`: the three
  channels of an RGB timeseries.
* :doc:`/dataset` for building 4D ``Volume`` and 2D ``Vertex`` data.


Implementation notes
~~~~~~~~~~~~~~~~~~~~

Details for scripting the viewer and for developers.

**On-demand timecourses.** The browser only holds the frames it displays.
Each click asks the Python server for that voxel's or vertex's timecourse
(the ``/timeseries`` handler in ``cortex.webgl.view``), which is why static
viewers, which have no server, cannot plot it; their panel shows "timeseries
unavailable". Dataviews pushed with ``viewer.addData`` (see
:doc:`/webgl`) are not plotted either, since the server
looks timecourses up in the data the viewer was started with.

**Long movies.** The viewer starts before the data is packed: ``webshow``
prints the URL straight away, and the page waits for the data. Volume
frames are packed into images only when the browser asks for them, and the
browser loads the first frame up front and the rest on the first playback
or frame-slider change. Display ranges of 4D data are computed one frame at
a time, so a long run does not need several copies of itself in memory.
