# Reading a completed run

1. `vent-analysis summary RUN_DIR` reports gross inward, gross outward and net outward flow in m³/h across the Ø100 mm roof aperture, integrated on the nearest grid plane to the roof.
2. `vent-analysis viewer RUN_DIR OUTPUT.html` writes a self-contained 3D viewer: an adjustable cut plane showing gauge pressure (presets plus free angle, tilt and offset), 3D velocity streamlines, and a field probe. Drag to orbit, scroll to zoom. The page embeds a bundled copy of three.js, so it opens offline from disk at full field resolution.

The viewer template lives in `viewer.html`; three.js r184 is vendored in `vendor/` and `vendor/make-bundle.mjs` regenerates the inlined `vendor/three-bundle.js`.

Both commands use the saved mask, grid and mean field and run on the CPU alone. Droplet simulations run through `vent-flow droplets`.
