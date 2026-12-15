# Revision W vent airflow

Open `Vent-W-flow-viewer.html` from the ZIP in `results/` in a modern browser. Select one of the five runs, choose a section orientation and move the slice. Hover over fluid to read its mean pressure and speed. In the 3D view, drag to orbit the mean streamlines. The outlines locate the roof, throat, lip and fan. Animated trails show direction. Their speed is illustrative.

The two PNGs show pressure and projected velocity on a longitudinal cut 16 mm off centre, clear of a mounting screw. Each plot has its own pressure scale. The CSV gives flux through the roof opening and the fan, with outward flow positive. Opposing flows through different parts of the same opening can produce a small net flux.

## Conditions

1. The six printed solids come from revision W. The model includes the printed finger guard, a 100 mm roof aperture, occupied screw bores, a roof sheet and two simplified 7 mm tall, 25 mm wide ridges separated by 155 mm clear. It omits the wire insect mesh.
2. An ideal single-cell actuator provides 15 Pa in still air, upwards for exhaust and downwards for intake. A quadratic pressure loss with coefficient 1.5 represents passive resistance in every run. The generic 120 mm fan has a 112 mm opening and 42 mm hub. Neither the head nor the resistance was fitted to a real fan. Rotor swirl, stationary blades and windmilling are unresolved.
3. Wind at 20, 50 or 100 km/h enters parallel to the ridges. The cabin boundaries and downstream boundary have ambient pressure. The sides and top of the exterior impose freestream in wind. The short open cabin, uniform approach wind and nearby outer boundaries limit extrapolation to a real van. There is no solar panel, vehicle-scale pressure field, crosswind yaw, water film or droplet transport.
4. Rust dispatches a D3Q19 regularized lattice Boltzmann solver through wgpu/Vulkan. Walls use halfway bounce-back, the fan uses a body force, and the Smagorinsky coefficient is 0.16. Air density is 1.2 kg/m³ and molecular kinematic viscosity is 0.000015 m²/s. The domain is approximately 320 × 420 × 160 mm. The baseline was run at both 2.5 mm and 1.6 mm spacing. The plots use the 1.6 mm run. Fine fillets are stair-stepped at these resolutions.
5. Each field averages the last 1,024 steps. On the fine grid this is 16.4 ms in the fan and 20 km/h cases, 9.4 ms at 50 km/h and 4.7 ms at 100 km/h. The CSV compares the two 512-step halves. That comparison measures short-window variability only. The viewer uses reduced data (3.2 mm horizontal, 1.6 mm vertical, signed square-root quantization per component). Plots and measurements use full-precision simulation output.

## Reproduce

From this directory, with Vulkan, Cargo, FreeCAD Python, VTK, NumPy and Matplotlib installed, run:

```sh
cargo build --release --locked
PYTHONPATH=/usr/lib/freecad/lib python geometry.py runs/base 2.5
PYTHONPATH=/usr/lib/freecad/lib python geometry.py runs/fine 1.6
PYTHONPATH=/usr/lib/freecad/lib python geometry.py runs/undercut 1.6 --undercut
python run.py runs/base 8191
python run.py runs/fine 12287
python run.py runs/undercut 12287 outlet wind100
python results.py runs/fine results
python compare.py > results/flow-summary.csv
(cd results && zip -9 Vent-W-flow-viewer.zip Vent-W-flow-viewer.html)
```

The variant cuts a smooth recess into the outer curb between 5 and 15 mm above the roof, preserving the crest, lid and installed height. It is a simulation variant only. The windward patch in the CSV covers radii 74–79 mm and heights 9–15 mm within about 26° of the upstream direction. It samples the same volume in both geometries.

A zero-head, zero-wind control returned exactly zero velocity and gauge pressure throughout. The solver rejects non-finite fields. This is an exploratory comparison without physical validation. A wet test can address droplet impact, splash, film drainage and water carried over the crest.

## Findings

| Condition | Net roof flow, 2.5 mm grid (m³/h) | Net roof flow, 1.6 mm grid (m³/h) |
|---|---:|---:|
| Still air, intake | −27.5 | −31.8 |
| Still air, exhaust | +19.1 | +23.2 |
| 20 km/h, fan off | −6.7 | −1.8 |
| 50 km/h, fan off | −18.9 | −4.4 |
| 100 km/h, fan off | −36.5 | −11.2 |

1. Exhaust rises through the throat, moves outward beneath the lid, and turns downward between the curb and the drip edge. The turn works in both grids. The fine-grid exhaust is 27% lower than intake at equal nominal head. The comparison includes the entire assembly, so that difference cannot be attributed to the curb alone.
2. At 100 km/h with the fan off, the fine grid predicts 29.7 m³/h inward and 18.4 m³/h outward simultaneously through different parts of the roof opening. Net flow is particularly sensitive to voxel size. The coarser grid predicts more than three times the fine-grid inward net flow. Treat the figures as simulation diagnostics.
3. The upstream wind bends under the drip edge and rises toward the curb crest. Gauge pressure alone cannot determine which droplets can clear that turn. In the baseline 100 km/h windward patch, the two grids give 215 and 210 Pa respectively, while mean upward velocity changes from 16.3 to 14.0 m/s. A wind-driven spray comparison with a dry collector below the throat would measure the outcome of interest directly.
4. In the same fine-grid comparison, the recessed curb lowered windward patch pressure from 210 to 174 Pa and upward velocity from 14.0 to 11.5 m/s at 100 km/h. Net inward roof flow rose from 11.2 to 13.0 m³/h. Still-air exhaust changed from 23.2 to 22.9 m³/h, smaller than the variation between grids. This is a candidate for a spray test. The cut spans only around two grid cells at its deepest.
