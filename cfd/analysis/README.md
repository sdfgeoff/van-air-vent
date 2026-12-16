# Reading a completed run

1. `vent-analysis summary RUN_DIR` reports gross inward, gross outward and net outward flow in m³/h across the Ø100 mm roof aperture, integrated on the nearest grid plane to the roof.
2. `vent-analysis viewer RUN_DIR OUTPUT.html` writes a self-contained viewer with pressure sections on three axes, in-plane and 3D streamlines, and a field probe. Horizontal samples are downsampled twofold for display. The summary uses full-resolution samples.

Both commands use the saved mask, grid and mean field. They run without FreeCAD or a GPU. Droplet simulations run through `vent-flow droplets`.
