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

## Curved CAD walls and lower channel

The original curved-wall runs used the triangle intersection along each resolved fluid-to-solid lattice link on the printed parts. Distances are rounded to 1/252 of the link length. The compute shader uses those distances for stationary no-slip linear interpolated bounce-back. Short links with no second fluid cell, synthetic geometry such as the roof and fan, and missing intersections use the midpoint rule. The later thin-wall update below extends this to segments with fluid at both ends. [Bouzidi, Firdaouss and Lallemand (2001)](https://doi.org/10.1063/1.1399290)

The lower channel is a CAD solid produced for this simulation. A revolved profile extends from 5 to 12 mm above the roof with a minimum radius of 66 mm. The channel ceiling sits 0.5 mm above the bottom of the lid. Its wall thickness and printability need a separate review before fabrication.

To reproduce the 100 km/h, fan-off comparison use Bash from this directory.

```sh
cargo build --release --locked
python check_wall_links.py
for design in w channel; do
    for resolution in coarse surface; do
        if [ "$resolution" = coarse ]; then spacing=2.5; steps=8191; else spacing=1.6; steps=12287; fi
        variant=()
        if [ "$design" = channel ]; then variant=(--channel); fi
        dir="runs/$design-$resolution"
        PYTHONPATH=/usr/lib/freecad/lib python geometry.py "$dir" "$spacing" --surface "${variant[@]}"
        python run.py "$dir" "$steps" wind100 --surface
    done
done
python channel_results.py
```

The geometry check exercises all 18 moving lattice directions on a sphere against the analytical wall crossings. A forced GPU case checks that curved walls affect the field and that crossing fractions of exactly one half reproduce the original solver byte for byte. These checks cover geometry and implementation. They do not establish accuracy for a physical van.

The horizontal plot marks two radial measurement windows in orange, 45° either side of the upstream centreline. They span radii 66–84 mm and heights 5–12 mm. Their summed signed flow measures air moving sideways through that fixed band. Air can enter and leave the band through its other boundaries, so this measure cannot be interpreted as a fraction of incoming air diverted away from the crest.

| Grid | Side windows, W → lower channel (m³/h) | Net flow inward through roof, W → lower channel (m³/h) |
|---|---:|---:|
| 2.5 mm | 12.21 → 14.15 | 26.89 → 33.15 |
| 1.6 mm | 13.79 → 16.84 | 4.18 → 3.66 |

The 100 km/h fan-off runs give 16–22% more sideways flow through the measurement windows. The change in net cabin flow reverses between grids. Rain ingress remains unmeasured. Unzip `results/Vent-W-channel-viewer.zip` to inspect either field on movable planes or in 3D. The dark solid cells in that viewer show the sampled mask. Orange points in `Vent-W-curved-walls.png` mark the finer wall locations used in the calculation.

## Blended lower channel

The smooth variant blends the floor into the flange and the 12 mm ceiling into the outer crest flank. The new transitions meet the adjacent curves tangentially. The STEP in `results/Smooth-Curb.step` is the simulation curb and passes the FreeCAD single-solid validity check.

To reproduce the additional 100 km/h case and the comparison figures, run:

```sh
PYTHONPATH=/usr/lib/freecad/lib python geometry.py runs/smooth-surface 1.6 --smooth-channel --surface
python run.py runs/smooth-surface 12287 wind100 --surface
python smooth_channel.py
```

Horizontal PNG sections now rasterize the tessellated CAD at the section elevation on a 0.2 mm display grid, including the screw cross sections. The underlying velocities still come from the 1.6 mm lattice. The interactive viewer uses its separately sampled solid mask. Sideways flow in the two measurement windows was 16.84 m³/h for the earlier lower channel and 17.07 m³/h for this blend. That difference has only been tested at one spacing.

## Thin curb crest and outer lid corner

Earlier wall preparation tested segments ending at solid lattice centres. Some segments crossed the narrow crest with air at both ends, which allowed the old solver to pass air through those links. Surface mode now checks segments near CAD triangles even when both centres are fluid, reflecting from the first hit in each direction. The short-link interpolation also checks the path to its backing cell. The regression in `check_wall_links.py` includes a plate 0.2 cells thick lying entirely between two fluid planes. It verifies both wall distances and a change in the GPU flow field. This treatment captures intersections along lattice links; smaller eddies and boundary layers still require spatial refinement.

The comparison uses the blended curb on both cases. The rounded-lid variant replaces the skirt-to-bevel bend with tangent circular arcs of 10 mm outside radius and 7.2 mm inside radius. The rolled drip edge stays at 11.5 mm and the top at 30 mm. `results/Rounded-Lid.step` is a simulation variant.

Use the same 100 km/h, fan-off conditions and both grid spacings to reproduce:

```bash
cargo build --release --locked
python check_wall_links.py
for lid in original round; do
    opt=()
    if [ "$lid" = round ]; then opt=(--round-lid); fi
    for spacing in 1.6 2.5; do
        dir="runs/lid-$lid"; steps=12287
        if [ "$spacing" = 2.5 ]; then dir="$dir-coarse"; steps=8191; fi
        PYTHONPATH=/usr/lib/freecad/lib python geometry.py "$dir" "$spacing" --smooth-channel --surface "${opt[@]}"
        python run.py "$dir" "$steps" wind100 --surface
    done
done
python lid_study.py
```

Report horizontal and vertical cuts together. Here they are at Z = 24 mm and X = 16.8 mm respectively. Solid silhouettes come from the CAD section; displayed velocities and pressures come from the simulation. The over-lid measurement integrates signed streamwise velocity through a fixed 80 × 20 mm window at Y = −60 mm, from Z = 30 to 50 mm, using identical physical limits in both meshes. It measures local bypass flow, not total drag or rain capture.

| Lattice spacing | Original lid, m³/h over lid | Rounded lid, m³/h over lid |
|---|---:|---:|
| 2.5 mm | 161.97 | 161.79 |
| 1.6 mm | 160.05 | 159.24 |

The radius produced no increase in this window. The difference between lid shapes was smaller than the change with grid refinement. Around the upper outer curb crest (radius 70.95–72.4 mm, height 14.55–15.88 mm), CAD rays found 1,601 directed crossings at 1.6 mm spacing. The previous solid-neighbour criterion captured 506 of them.

## Full quarter-round lid

The full-round variant replaces the complete chamfer with quarter-circle arcs tangent to the flat top and vertical skirt. The outer arc has a radius of 14.4 mm, the inner arc 11.6 mm. The flat meets the outer arc at radius 71 mm. Maximum lid height is 30 mm, outer diameter is 170.8 mm, and the rolled drip edge bottoms at 11.5 mm. All three variants use the same blended curb and corrected thin-wall solver.

From this directory, after reproducing the two earlier lid runs:

```bash
for spacing in 1.6 2.5; do
    dir=runs/lid-full; steps=12287
    if [ "$spacing" = 2.5 ]; then dir="$dir-coarse"; steps=8191; fi
    PYTHONPATH=/usr/lib/freecad/lib python geometry.py "$dir" "$spacing" --smooth-channel --full-round-lid --surface
    python run.py "$dir" "$steps" wind100 --surface
done
python full_round.py
```

The secondary near-wall diagnostic samples longitudinal velocity at Z = 32 mm over X = −22…22 mm and Y = −65…−15 mm. All three lids are flat at 30 mm under the entire sampling patch. The percentage of the patch with negative mean velocity indicates local reverse flow. The exact percentage is sensitive to resolution so close to the surface.

| Grid | Original chamfer | Rounded lower corner | Full quarter-round |
|---|---:|---:|---:|
| 1.6 mm | 160.05 | 159.24 | 171.87 |
| 2.5 mm | 161.97 | 161.79 | 174.69 |

Values are m³/h through the same over-lid window. The full quarter-round increased local over-lid flow by 7.4–7.9% versus the original. Reverse flow on the sampling patch diminished on both grids, but its area for the full round ranged from 0% on the coarse grid to 81% on the fine grid. These results do not resolve full flow attachment, total drag or rain rejection.

## Flared drip edge on the full-round crown

The simulation variant uses an 18° outward skirt angle measured from vertical. Both straight flanks are tangent to the crown and to the rounded tip. The minimum tip height is 11.5 mm and maximum lid height is 30 mm. Generate the two additional cases with the full-round study commands above, substituting `--flared-lid` for `--full-round-lid` and `lid-flare` for `lid-full`. Run `python flared_lid.py` to render paired sections and print the flow comparison.

| Grid | Vertical skirt, over-lid m³/h | 18° flare, over-lid m³/h | Net inward roof flow, vertical → flared (m³/h) |
|---|---:|---:|---:|
| 1.6 mm | 171.87 | 171.30 | 5.34 → 7.79 |
| 2.5 mm | 174.69 | 174.41 | 30.90 → 31.73 |

The flare increases diameter from 170.8 to 173.93 mm. Both grids put the change in over-lid flow below 0.4%. The direction of change in inward roof flow agrees but the absolute figures are strongly grid-dependent. These air-only cases do not evaluate water ingress.
