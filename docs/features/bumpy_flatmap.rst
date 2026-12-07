Bumpy flatmap
=============

The ``bumpy_flatmap`` surface control in the :doc:`/webgl` gives the flatmap
shaded relief, so the gyri and sulci stay readable after unfolding, even
under data.

.. Made by make_bumpy_flatmap_gif.py in this directory.

.. image:: bumpy_flatmap.gif
   :width: 80%
   :align: center
   :alt: A brain unfolding into a flatmap with bumpy_flatmap on, so gyri
         read as ridges and sulci as valleys. The relief is switched off and
         on, then the flatmap is tilted and its relief exaggerated with
         bumpy_flatmap_scale.


Using it
~~~~~~~~

1. Open a viewer, e.g. ``cortex.webshow(cortex.Volume.random("S1", "fullhead"))``.
2. Tick **bumpy_flatmap** in the surface controls (**Open Controls**, upper
   right).
3. Drag **unfold** to the flatmap. The relief appears over the second half
   of the unfold, between the inflated surface and the flatmap.

The relief takes a few seconds per hemisphere to compute, and is cached in
the subject's filestore entry like any other surface info.

To turn it on by default, set ``bumpy_flatmap = true`` in the
``[webgl_viewopts]`` section of ``options.cfg`` (see :doc:`/install`).

What the relief shows
^^^^^^^^^^^^^^^^^^^^^

The relief is the shape a slab of cortex would take if it were peeled off
the white matter and laid flat: thicker where the pia carries more area than
the white matter beneath it, which is over a gyral crown, and thinner in a
sulcal fundus.


Options
~~~~~~~

Both are surface controls in the viewer and settings in
``[webgl_viewopts]``.

=========================  ====================================================
Option                     Effect
=========================  ====================================================
``bumpy_flatmap``          Gives the flatmap relief. Default off.
``bumpy_flatmap_scale``    Exaggerates the relief; 1.0 is true scale.
                           Default 1.55.
=========================  ====================================================

At 1.0 the bumps are at their true scale, which for a 2-5 mm slab is subtle
next to a whole flatmap, so the default exaggerates somewhat; larger values
make the folding easier still to read. The relief is purely vertical, as on
a topographic map, so turning it up does not move anything sideways relative
to the data drawn underneath. The slider starts at the configured value and
runs from 0 to five times true scale, or to twice the configured value if
that is already higher. It does nothing while ``bumpy_flatmap`` is off.

Lighting
^^^^^^^^

Unfolding towards a flatmap normally drives illumination to fully uniform
and specularity to zero, since a flat sheet has no shape for directional
lighting to reveal. With ``bumpy_flatmap`` on, unfolding drives top-left
lighting to 1 instead, which is the direction that reads as shaded relief.

The lighting sliders (see :doc:`/webgl_controls`) move to show the values in effect
and can still be dragged afterwards; the next change to ``unfold`` or
``bumpy_flatmap`` drives them back from the configured defaults.


See also
~~~~~~~~

* :ref:`sphx_glr_auto_examples_surface_analyses_plot_bumpy_flatmap.py`, for
  why this quantity rather than cortical thickness.
* :class:`cortex.polyutils.FlatSlab` for the quantity, and
  :mod:`cortex.polyutils.bumpy` for why it is that one.


Implementation notes
~~~~~~~~~~~~~~~~~~~~

Details for scripting the viewer and for developers.

**Exaggeration.** The shading follows ``bumpy_flatmap_scale``, since a
height field scaled by *s* has a normal whose in-plane components scale by
*s* and whose out-of-plane component does not. Being a display setting, it
does not invalidate the cached geometry, so it can be dragged around freely.

**Folded surfaces.** The anatomical and inflated surfaces are untouched by
the relief. The offsets are in the flatmap's own coordinates, which have no
meaning on a folded surface.
