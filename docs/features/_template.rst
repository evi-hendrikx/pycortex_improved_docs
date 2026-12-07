.. Template for a page in the sidebar's Advanced visualization section. Not
   built: it is in exclude_patterns in conf.py. Copy it to
   features/<name>.rst, fill it in, and delete these comments. Optional
   sections can be left out.

   When adding the page:

   * index.rst: add it to the "Advanced visualization" toctree with a
     " (NEW!)" suffix, e.g. ``My feature (NEW!) <features/my_feature>``.
     Keep NEW! out of the page title.
   * overview.rst: add a one-line bullet under "Phase 3: have fun exploring!".
   * The page that owns the area the feature extends (e.g. webgl.rst):
     add a one-line "See :doc:`/features/my_feature`" pointer.
   * Put images next to the page in docs/features/.

   Headings: = for the title, ~ for sections, ^ for subsections. The
   sections are fixed: Using it, Options, See also, Implementation notes,
   in that order. Anything else goes in a ^ subsection of Using it or
   Options, never in a new ~ section.


Feature name
============

.. One to three sentences: what the feature does, for whom, and where it lives
   (a viewer menu, a function, a config option). Link the page it extends.

In the :doc:`/webgl`, **menu > item** does X, so that Y.

.. Required for anything visual: show the result before describing any
   controls. A before/after pair or a short GIF is ideal. Write alt text.

.. image:: my_feature.png
   :width: 80%
   :align: center
   :alt: What the image shows.


Using it
~~~~~~~~

.. The shortest path to seeing the feature work, starting from a viewer or
   a plain pycortex call on the bundled S1 subject. Numbered steps for UI
   features; a runnable snippet for Python features. Say how to make it
   the default if there is a config option.

1. Open a viewer, e.g. ``cortex.webshow(cortex.Volume.random("S1", "fullhead"))``.
2. Tick **my_feature** under **surface > ...**.

To turn it on by default, set ``my_feature = true`` in the
``[webgl_viewopts]`` section of ``options.cfg`` (see :doc:`/install`).

.. Optional subsections, each named for its topic, for workflows beyond
   the shortest path (e.g. "Saving views"). If the result needs
   interpreting (what a color, height or value stands for), add a short
   subsection named for what it explains, e.g. "What the relief shows".
   If one sentence covers it, put it in the intro instead. Leave
   derivations to the docstring or gallery example and link them under
   See also.

What X shows
^^^^^^^^^^^^

...


Options
~~~~~~~

.. One row per control or setting; one line each. Say where each one is set
   (slider, menu, config, keyword argument) and its default.

=========================  ====================================================
Option                     Effect
=========================  ====================================================
``my_feature``             Turns the feature on. Default off.
``my_feature_scale``       How strongly X is applied. Default 1.0.
=========================  ====================================================


.. Optional subsections, each named for its topic (e.g. "Lighting",
   "Reference traces"), for an option that needs more than a table row,
   or for a second group of options with its own table (e.g. "Smoothing",
   "Rendering").

Lighting
^^^^^^^^

...


See also
~~~~~~~~

.. Gallery example, API reference, related pages.

* :ref:`sphx_glr_auto_examples_<folder>_plot_my_feature.py`
* :func:`cortex.module.function`


Implementation notes (optional)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. Last on the page. For scripting and developers: caching, file formats,
   backwards compatibility, interactions with other settings, edge cases.
   Bold lead-in per paragraph, as in camera_views_animations.rst.

Details for scripting the viewer and for developers.

**Caching.** ...
