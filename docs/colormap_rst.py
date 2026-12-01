"""
This will make the colormaps.rst file for the docs page.

Run from the docs/ directory (the Makefile does this). Colormaps are grouped
by the GROUPS table below; any colormap not listed there ends up under
"Other", so new colormaps are never dropped. A colormap is shown as a 2D
swatch when its PNG is square.
"""
import os
import struct

path_to_colormaps = "../filestore/colormaps/"
all_names = sorted(f[:-4] for f in os.listdir(path_to_colormaps) if f.endswith(".png"))


def png_size(name):
    with open(os.path.join(path_to_colormaps, name + ".png"), "rb") as f:
        header = f.read(24)
    return struct.unpack(">II", header[16:24])  # width, height


def is_2d(name):
    width, height = png_size(name)
    return height > 1 and abs(width - height) < width / 2


# Base names only; reversed versions (name + "_r") are not shown separately.
GROUPS = [
    ("Diverging",
     "For signed data centered on zero: one hue for negative values, another "
     "for positive, and a neutral middle. Set ``vmin = -vmax`` so zero lands "
     "in the middle.",
     ["RdBu", "coolwarm", "bwr", "seismic", "BuWtRd", "BuBkRd", "RdGy",
      "PuOr", "BrBG", "PRGn", "PiYG", "RdYlBu", "RdYlGn", "spectral",
      "GreenWhiteRed", "GreenWhiteBlue", "RGrB_tsi", "CyanBlueGrayRedPink"]),
    ("Sequential",
     "For data that only goes one way (variance explained, eccentricity, "
     "thickness): light to dark, or dark to light.",
     ["viridis", "plasma", "inferno", "magma", "cubehelix", "hot", "afmhot",
      "fire", "autumn", "autumnblack", "autumn_blkmin", "gist_heat", "copper",
      "bone", "pink", "gray", "gist_gray", "gist_yarg", "binary", "cool",
      "spring", "summer", "winter", "Blues", "BuGn", "BuPu", "GnBu", "Greens",
      "Greys", "OrRd", "Oranges", "PuBu", "PuBuGn", "PuRd", "Purples", "RdPu",
      "Reds", "YlGn", "YlGnBu", "YlOrBr", "YlOrRd"]),
    ("Cyclic",
     "For angles and phases (e.g. polar angle in retinotopy): both ends of "
     "the colormap are the same color, so values that wrap around look "
     "continuous.",
     ["hsv", "Retinotopy_RYBCR"]),
    ("2D",
     "For two values per point, with :class:`cortex.Volume2D` / "
     ":class:`cortex.Vertex2D`. Maps named ``*_alpha`` use the second value "
     "as opacity, e.g. to fade out unreliable values; ``*_covar`` maps "
     "combine a value with a covariate.",
     None),  # filled with every square colormap
    ("Categorical and atlas labels",
     "For labels rather than quantities: distinct colors with no order.",
     ["Set1", "Set2", "Set3", "Accent", "Dark2", "Paired", "Pastel1",
      "Pastel2", "BPROG", "BROYG", "HCP_MMP1", "freesurfer_aseg_256", "flag",
      "prism"]),
    ("Multi-hue and rainbow",
     "Many hues in a row. They make small differences look like large ones "
     "and are hard to read in grayscale, so prefer a sequential or diverging "
     "map unless you need to match an existing figure.",
     ["jet", "rainbow", "gist_rainbow", "nipy_spectral", "gist_ncar", "J4",
      "J4R", "J4s", "J5", "J5R", "J6", "J6R", "brg", "gnuplot", "gnuplot2",
      "gist_earth", "gist_stern", "ocean", "terrain"]),
]

intro = """\
Colormaps
=========

A standard (1D) colormap maps one value per vertex/voxel to a color. A
:ref:`2D colormap <cmap-2d>` maps a *pair* of values to one color, for
:class:`cortex.Volume2D` / :class:`cortex.Vertex2D`; see the demo on
:doc:`overview` and :ref:`sphx_glr_auto_examples_datasets_plot_volume2D.py`.
If you already have colors per voxel/vertex, use :class:`cortex.VolumeRGB` /
:class:`cortex.VertexRGB` instead, which need no colormap.


Which colormap to pick
----------------------

* **Signed data** (betas, t-values, correlations): a :ref:`diverging
  <cmap-diverging>` map such as ``RdBu_r`` (the default) or ``coolwarm``,
  with ``vmin = -vmax``.
* **Positive-only data** (variance explained, eccentricity): a
  :ref:`sequential <cmap-sequential>` map such as ``viridis`` or ``inferno``.
* **Angles and phases** (polar angle): a :ref:`cyclic <cmap-cyclic>` map
  such as ``hsv`` or ``Retinotopy_RYBCR``.
* **Two values per point**, or a value plus how much to trust it: a
  :ref:`2D <cmap-2d>` map with ``Volume2D`` / ``Vertex2D``.


Using a colormap
----------------

Pass the colormap's name as ``cmap`` when you make the dataview, with
``vmin`` and ``vmax`` for its range::

    volume = cortex.Volume(data, "S1", "fullhead", cmap="RdBu_r", vmin=-3, vmax=3)

Add ``_r`` to a name to reverse the colormap (``RdBu`` / ``RdBu_r``). The
default is ``RdBu_r``, and ``PU_BuOr_covar`` for 2D dataviews; both are set
in ``options.cfg``.

To use a colormap of your own in both static flatmaps and the WebGL viewer,
save a matplotlib colormap into pycortex's colormaps directory (the
``colormaps`` option in the ``[webgl]`` section of ``options.cfg``)::

    cortex.utils.add_cmap(my_matplotlib_cmap, "my_cmap")

and then use ``cmap="my_cmap"``.


All colormaps
-------------

Reversed versions (``_r``) are not shown.

"""

rst_file = open("colormaps.rst", "w")
rst_file.write(intro)

twod = [n for n in all_names if is_2d(n)]
shown = set()


def base_names(names):
    # drop "X_r" when "X" exists; keep it otherwise (e.g. RdBu_2D_r alone)
    return [n for n in names
            if not (n.endswith("_r") and n[:-2] in all_names)]


def write_swatch(name):
    rst_file.write(name + "\n\n")
    rst_file.write(".. image:: {}\n".format(os.path.join(path_to_colormaps, name + ".png")))
    if is_2d(name):
        rst_file.write("   :height: 150px\n   :width: 150px\n\n\n")
    else:
        rst_file.write("   :height: 25px\n   :width: 200px\n\n\n")


def write_group(title, text, names):
    label = "cmap-" + title.split()[0].lower()
    rst_file.write(".. _{}:\n\n{}\n{}\n\n{}\n\n".format(label, title, "~" * len(title), text))
    for name in names:
        write_swatch(name)
        shown.add(name)
        if name + "_r" in all_names:
            shown.add(name + "_r")


for title, text, names in GROUPS:
    if names is None:
        names = base_names(twod)
    else:
        names = [n for n in names if n in all_names and n not in twod]
    write_group(title, text, names)

# shown reversed versions of shown 2D maps too
shown.update(n for n in twod if n.endswith("_r") and n[:-2] in shown)
other = base_names([n for n in all_names if n not in shown])
if other:
    write_group("Other", "Colormaps not sorted into a group above.", other)

rst_file.close()
