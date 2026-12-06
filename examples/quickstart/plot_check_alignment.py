# -*- coding: utf-8 -*-
"""
=================================
Sanity-checking an alignment
=================================

Once you've computed a transform (see :doc:`/align`), the reliable check is
to look at the surface contours over the reference image in FreeView, with
``cortex.align.manual(subject, xfmname, inspect_only=True)``. A quicker
first look: run the transform's own EPI reference volume through itself
and look at the result on the flatmap. This only catches gross errors,
such as large dark patches where the surface samples outside the brain.

This example runs that first look against the bundled ``S1`` subject's
``fullhead`` transform, so there's nothing to align and nothing to
download -- it's meant to show you what the check itself looks like, not
to compute a new alignment (for that, see :doc:`/align`).
"""

import matplotlib.pyplot as plt

import cortex

subject = "S1"
xfmname = "fullhead"

###############################################################################
# Load the transform and pull out its stored reference volume -- the actual
# functional (EPI) scan this transform was computed against, saved
# alongside it precisely to make this kind of check possible (see
# :doc:`/database`).
xfm = cortex.db.get_xfm(subject, xfmname, xfmtype="coord")

# nibabel images are indexed (x, y, z); cortex.Volume expects 3D data as
# (z, y, x), the same convention get_mask() already returns -- so
# transpose before handing it to Volume.
reference_volume = xfm.reference.get_fdata().T

###############################################################################
# Feed the reference volume straight back through its own transform and
# look at the resulting flatmap.
volume = cortex.Volume(reference_volume, subject, xfmname, cmap="gray")

cortex.quickshow(volume, with_curvature=True, with_colorbar=True)
plt.show()

###############################################################################
# What to look for
# -----------------
# ``S1``'s ``fullhead`` transform is a real, previously-verified alignment,
# so the surface samples brain everywhere and the flatmap shows plausible
# EPI intensities across the whole cortex. If you run this on a transform
# of your own and see large dark patches, the surface is sampling outside
# the brain and the alignment is badly off. A flatmap that looks fine does
# not prove a good alignment, though: a misalignment of a few millimetres
# still gives a smooth, plausible-looking map. Check the contours with
# ``cortex.align.manual(subject, xfmname, inspect_only=True)``, and fix the
# alignment if needed (see the :ref:`manual alignment <manual-alignment>`
# section of :doc:`/align`).
