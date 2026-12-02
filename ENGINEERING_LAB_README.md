# Motorcorp Engineering Lab

The current Engineering Lab is an original interactive 2D SVG/vector exploded assembly study. It uses Django database records from `MotorcycleComponent` and `MotorcycleModelComponent`; it does not load GLB, Three.js, WebGL or manufacturer CAD assets.

Users can select component rows, highlight the related assembly group, adjust the separation slider, reassemble the view and toggle diagram labels. The page is intentionally lightweight and runs without external 3D dependencies. Its geometry is educational and illustrative, not a manufacturer-specific repair diagram.
