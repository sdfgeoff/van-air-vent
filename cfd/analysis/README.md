# Reading a completed run

1. `vent-analysis summary RUN_DIR` reports gross inward, gross outward and net outward flow in m³/h across the Ø100 mm roof aperture, integrated on the nearest grid plane to the roof.
2. `vent-analysis viewer RUN_DIR OUTPUT.html` writes a self-contained 3D viewer: an adjustable cut plane showing gauge pressure (presets plus free angle, tilt and offset), 3D velocity streamlines, and a field probe. Drag to orbit, scroll to zoom. The page embeds a bundled copy of three.js, so it opens offline from disk at full field resolution.

The viewer template lives in `viewer.html`; three.js r184 is vendored in `vendor/` and `vendor/make-bundle.mjs` regenerates the inlined `vendor/three-bundle.js`.

Both commands use the saved mask, grid and mean field and run on the CPU alone. Droplet simulations run through `vent-flow droplets`.

Generate paired vertical and horizontal sections from wall-link-enabled runs
with Python, NumPy and Matplotlib. Repeat `--run` to compare designs.

    python3 cfd/analysis/plot_slices.py comparison.png --run Reference build/reference --run Baffled build/baffled

The pressure squares and velocity arrows are samples at fluid nodes. Black
points are in-plane wall-link intersections decoded from the saved run, including
halfway boundaries for solid neighbours without a stored CAD intersection.
Use `--x`, `--z` and the two bounds options to select the section and framing.

Curved arrows follow the interpolated mean in-plane velocity for 0.30 ms, so
a uniform 30 m/s flow produces a 9 mm trace. Traces stop at the edge of
interpolation squares with solid nodes or wall crossings. The blank space near
a wall therefore does not establish that the air there is still.
