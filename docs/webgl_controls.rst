WebGL viewer controls
=====================

Lookup tables for the keyboard, mouse and control panel of the
:doc:`WebGL viewer <webgl>`. You don't need them to get started.


Keyboard shortcuts
------------------

The same list is shown in the viewer when you press **h**.

=============   ====================================
Key             Action
=============   ====================================
f               flatten brain
i 	            inflate brain
k 	            inflate brain to surface cuts
r               fold brain into original coordinates (without moving camera)
t               reset entire view (fold brain, reset camera position, rotation, and zoom)
shift + wheel   change inflation level
p               show pial surface
u               show fiducial surface
y               show white matter surface
l               toggle labels
h               toggle keyboard shortcut overview
+/-	            switch between datasets
e               toggle X slice
d               toggle Y slice
c               toggle Z slice
q/w             switch between X slices
a/s             switch between Y slices
z/x             switch between Z slices
o               toggle data opacity
m               toggle multiple layers
alt + wheel     change cortical depth
shift + l       toggle left hemisphere
shift + r       toggle right hemisphere
shift + s       save current view as png
=============   ====================================


Mouse and trackpad controls
---------------------------

The camera is driven directly from the 3D view.

============================   ====================================
Action                         Effect
============================   ====================================
left-click and drag            rotate the brain (pan, when flattened)
shift or middle-click + drag   pan the view
ctrl or right-click + drag     zoom in and out
scroll wheel                   zoom in and out
pinch                          zoom in and out
============================   ====================================

Pinch-to-zoom works both on laptop trackpads and on touchscreens, and zooms the
brain rather than the surrounding web page.


View controls
-------------

The control panel opened by **Open Controls** (upper right corner).

Camera controls
^^^^^^^^^^^^^^^

======== =====================================================
name     description
======== =====================================================
azimuth  camera rotation within the xy plane
altitude angle above the xy plane
radius   zoom level
fold     fold brain into original coordinates
reset    reset entire view (position, rotation, zoom, fold)
inflate  inflate cortical surface
flatten  flatten cortical surface
======== =====================================================


Surface controls
^^^^^^^^^^^^^^^^

=================== ==================================
name                description
=================== ==================================
unfold              level of unfolding
pivot               angle between hemispheres
shift               distance between hemispheres
depth               cortical depth
bumpy_flatmap       give the flatmap relief
bumpy_flatmap_scale how much to exaggerate that relief
left                toggle left hemisphere
right               toggle right hemisphere
=================== ==================================


Lighting controls
^^^^^^^^^^^^^^^^^

These live in the ``lighting`` sub-menu of the surface controls.

==================== ==========================================================
name                 description
==================== ==========================================================
topleft_lighting     crossfade from the default headlight (0) to a light from
                     the upper left (1)
uniform_illumination how flat and shadowless the illumination is, 0 to 1
specularity          specular reflection level
==================== ==========================================================

See :doc:`/features/bumpy_flatmap` for how unfolding drives these,
and for the ``bumpy_flatmap`` relief.


Overlay controls
^^^^^^^^^^^^^^^^

======= ===================
name 	description
======= ===================
visible toggle roi outlines
labels  toggle roi labels
======= ===================
