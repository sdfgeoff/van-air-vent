# Simulator

`vent-flow flow INSTALLED_MESHES CASE_JSON NEW_RUN_DIR` snapshots the installed STL files and hashes them, rotates the geometry into the wind frame, prepares the fluid/solid mask and curved-wall intersections, and runs the wgpu D3Q19 solver. The domain is 320 × 420 × 160 mm. The case specifies grid spacing, wind relative to the ridges, wind velocity, fan pressure head and averaging window. Positive fan pressure is exhaust. Negative pressure is intake. The mesh screen is omitted. The numerical fan is an annular actuator.

The run contains its case, grid origin and dimensions, geometry snapshot, mask, wall links and mean field. Each field cell is four little-endian f32 values (ux, uy, uz in m/s and gauge pressure in Pa), with X varying fastest. See the root README for commands.

`vent-flow droplets RUN_DIR rain|spray` simulates four droplet sizes in the saved flow, including gravity, drag, roof collisions and triangle intersections. The 6,572 launches are followed for up to 60 ms. The simulator writes a CSV of counts by size. Rain starts upstream at case wind speed and terminal fall speed. Spray uses a fixed wet-roof launch distribution. A near-seam event is entry to R73.5–75.5 mm at Z1.5–4.2 mm. An upper-crest hit is first impact at R65–75 mm, Z12–15.88 mm. The simulation stops on contact and does not predict rebound, films or leakage.
