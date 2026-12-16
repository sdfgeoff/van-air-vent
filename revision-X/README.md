Open Vent-X.FCStd to edit the compact prototype. Expand **Lid — rounded** and
**Rounded lid rim** to edit the radial profile sketch. Under **Curb — smooth
cutout**, expand **Curb cutout** to edit its profile sketch. Horizontal sketch
coordinates are radii and vertical coordinates are heights, in millimetres.
Close the sketch and recompute to update the solid.

Revision W supplies the lid centre, mounting features and remaining parts.
The CFD geometry exporter reads the finished solids from this document when
called with both --smooth-channel and --full-round-lid.
