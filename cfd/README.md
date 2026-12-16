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

### Wind ingress and the round external guard

The design in `results/Vent-weather-ring-CAD.zip` adds an inclined wind guard around the flared lid. The outer ring rises from radius 112 mm at height 10.6 mm to radius 103.5 mm at height 25 mm. Eight 2.8 mm wide bridges join it to the lid. The cap is sealed and still reaches 30 mm. The clearances assume 7 mm high ridges bounding a 155 mm wide flat roof strip. The assembly uses the smooth-channel curb, revision W interior and the eight M4 roof screws on a 125 mm pitch circle. The ZIP contains STEP solids and bed-oriented print STLs. The ring requires supports when printing the lid upside down.

The main comparison is the previous flared lid with and without this outer ring on the **same curb**. The results CSV treats local inward and outward flow at the roof separately. Inward is the integral of the negative part of the time-averaged vertical velocity through the 100 mm opening. Net outward equals outward minus inward. This metric can miss rapid flow reversals within the averaging window. The narrow domain includes the roof ridges and omits the solar panel, vehicle body and mesh resistance. The simulations use a generic annular pressure source for the fan and the same stationary annulus when switched off.

To regenerate the selected headwind cases, run from `cfd/` with the solver built. Select `--crosswind` or `--quartering` on the geometry command to rotate the installation relative to the inlet wind. The quartering comparison uses the 2.5 mm grid.

```sh
for design in lid-flare guard-flare; do
    opt=--flared-lid
    if [ "$design" = guard-flare ]; then opt=--guard-flare; fi
    for dx in 2.5 1.6; do
        dir=runs/$design
        steps=12287
        cases=wind100
        if [ "$dx" = 2.5 ]; then
            dir=$dir-coarse
            steps=8191
            cases="wind100 wind50 wind20 intake outlet"
        fi
        PYTHONPATH=/usr/lib/freecad/lib python geometry.py "$dir" "$dx" --surface --smooth-channel "$opt"
        python run.py "$dir" "$steps" $cases --surface
    done
done
PYTHONPATH=/usr/lib/freecad/lib python weather_area.py runs/guard-flare
python rain_screen.py runs/guard-flare > runs/guard-flare/rain.csv
python rain_screen.py --spray runs/guard-flare >> runs/guard-flare/rain.csv
python weather_metrics.py
blender -b -P weather_export.py
```

For the paired section sheets, generate the reference and guarded 90° cases in
`runs/ref-yaw` and `runs/guard-flare-yaw`, then run `python weather_study.py --sections`.
The profile sheet also uses `runs/baffle-coarse` and `runs/guard-flare-coarse`.
Alternative CAD shapes use `--shield6`, `--shield12`, `--canopy`, `--baffle`, `--swept-short`,
`--swept`, `--wind-ring` or `--side-open` in place of the flared lid flag.
The comparison with the stock W curb omits `--smooth-channel`.

**Droplets.** Each 100 km/h fine-grid case releases 1,643 point droplets of each diameter
(0.05, 0.1, 0.5 and 1.5 mm). Falling droplets start 130 mm upstream with the wind velocity
and their still-air settling velocity. A separate sensitivity case launches spray from
2 mm above the roof at 15 m/s horizontally and 0.5–7 m/s upward. These artificial launch
distributions give comparable counts. They do not represent a measured rainfall rate.
The integrator uses the mean 3D air velocity, gravity and spherical drag, tests each 25 µs
segment against the CAD triangles, and stops at the first solid contact. Roof and ridge
contacts use their analytical bounds. The three counters record entry within radius
74 mm below height 24 mm near the outside of the curb, passage inside radius 62 mm above
the curb crest and below the lid, and passage through the roof hole. The final column
counts any particles still in the domain after 60 ms. Impacts can produce splash, films
and subsequent dripping in service. These processes and gusts are outside this model.
[Drag correlation](https://cpp.openfoam.org/v12/SchillerNaumann_8C_source.html)

**CAD areas.** The OpenCascade check cuts axial, radial, diagonal and annular sections
against the solids, fasteners and roof ridges. It also applies the nominal open fraction
of the 0.70 mm aperture / 0.15 mm wire screen. The tightest sampled section measures
50.71 cm² diagonally over the curb, the outlet at least 51.36 cm² in the radial sweep,
and the upper opening around the wind guard 75.53 cm². Print tolerances and sealant
intrusion can consume the small margin at the crest.

The fine headwind run gives 29.9 → 4.8 m³/h inward at the roof, compared with
37.9 → 16.6 on the coarse grid. The corresponding coarse-grid values at 20 and
50 km/h are 7.8 → 3.9 and 18.8 → 8.4. In a fine-grid direct crosswind, the ring
reduces inward flow from 2.76 to 0.13 m³/h while increasing net exhaust from 24
to 90 m³/h. The ring can therefore produce substantial passive ventilation.
These values characterize the modelled installation and grid sensitivity.

For headwind rain near the **outer curb**, the corrected first-impact counts are
542 → 416 in falling rain and 1,708 → 2,128 for upward roof spray, out of 6,572
specified launches per lid in each case. Neither lid passed a tracked particle
through the roof. An early preview accidentally included an inverted print STL
in the tracer. The stored counts and both final fine-grid plots use the exact same
installed-part list as the flow solver. Run `python weather_trails.py` for the
matched droplet path illustration.

The original single-crest compact prototype pairs `results/Full-Round-Lid.step` with
`results/Smooth-Curb.step`. The lid is 170.8 mm across and 30 mm high. Its drip
edge stands 11.5 mm above the roof and clears the nominal ridges by 4.5 mm.
The smallest sampled passage is 50.66 cm² around the outer turn. At the 84 mm
drip radius the outlet area is 51.38 cm². Lowering the whole rim by 1 mm removes
2π × 84 mm × 1 mm from this section, leaving 46.10 cm². Keep the existing rim
height for the 50 cm² target.

### Compact drained curb study

The native assembly in commit 7812589 is the two-crest prototype. Its curb
(`twin` in the CSVs) adds a 15 mm high rounded splash lip below the cover with
eight full-height 7 mm drain gaps, 45° apart. Its widest diameter is 150.5 mm.
The rounded cap is 176.8 mm in diameter and rises 30 mm above the roof. The roof
hole, bolt pattern and removable mesh retainer carry over. The curb gained 11.7 cm³
of solid material. Both bed-oriented STL exports are closed manifold meshes.

Compared with the single-crest vent, fine-grid 100 km/h inward flow at the
roof changed from 25.6 to 22.5 m³/h. The 2.5 mm grid gave 38.2 to 36.8 m³/h.
At 45° on the coarse grid the change went the other way (12.1 to 13.8 m³/h).
For the coarse-grid 15 Pa actuator in still air, intake was 26.1 to 27.1 m³/h
and exhaust was 24.9 to 26.5 m³/h. The minimum sampled geometric passage is
50.71 cm². The roof ridges are included.

For each orientation and lid, 6,572 droplets were released per launch scenario.
The upper-crest metric counts first CAD impacts at radius 65–72.3 mm and height
12–15.88 mm, on the original upper curb or retaining ring. The added outer
crest is outside that measurement region at those heights. Fine-grid headwind
roof-spray hits there fell from 336 to 41; no headwind particle crossed through
the roof opening in either design. This test ends at first impact. It cannot
predict splash after impact, water films, drain clogging or real leakage.
`Vent-compact-crest.csv` also gives matched oblique-wind and crosswind results.
The outer-gallery counters measure penetration to fixed radii; the air volume
inside those radii changes when a lip is added.

The other trial names are `shoulder` (solid sloping fill in the recess), `lip`
(8.7 mm splash lip; rejected at 49.06 cm²), `inset` (same lip moved inward 1.6 mm)
and `high` (inset lip raised 2.4 mm). `lid-full` is the baseline from commit
d17d806. To reproduce baseline vs preferred geometry, export that earlier native
document with git show and pass its path with --assembly=PATH to geometry.py for
the baseline. Use the current document for the preferred trial with the same flags.
Run rain_screen.py with --crest-impacts for the wetting metric and --spray to
launch upward spray. Use compact_results.py to collate completed cases.

### Filled curb under wind and fan suction

At commit 7812589's geometry, build the alternative with
`PYTHONPATH=/usr/lib/freecad/lib python filled_trial.py runs/filled-intake/Trial.FCStd`
after creating its output directory. Voxelize with the compact prototype flags
and that assembly override. Compare to the original at 2.5 mm, both with
100 km/h headwind, -15 Pa fan forcing, 8191 solver steps, averaging from 7167.
Trace both launch sets with rain_screen.py using the combined field as wind100.bin.
The lid STL hashes match. Minimum sampled area is 50.71 cm² for both.
Results are in Vent-filled-intake.csv. Direct trajectories stop on contact;
film transport and rebound are outside this comparison. A few fine droplets
were still airborne at the 60 ms cutoff.

### Open undercut, curb edge and internal baffle trials

The matched reference is the open recess and 170.8 mm rounded lid. Recreate
the trial source with the following commands from this directory:

```sh
mkdir -p runs/open-study
git show d17d806:design/Vent.FCStd > runs/open-study/Base.FCStd
python_env=/usr/lib/freecad/lib
for profile in baseline low shallow rounded baffle low-supported; do
    PYTHONPATH="$python_env" python open_trials.py "$profile"
    dir="runs/open-study/$profile"
    PYTHONPATH="$python_env" python geometry.py "$dir" 2.5 --assembly="$dir/Trial.FCStd" --smooth-channel --full-round-lid --surface
done
```

Use the same headwind and intake solver settings as the filled-curb comparison
above. For baseline and low-supported also voxelize the same trial documents
at 1.6 mm into folders with suffix `-fine`, using each grid.json for solver
dimensions and origin. Run `rain_screen.py --spray --seam-report FOLDER` on
each field, saving its stdout as spray.csv. Run `weather_area.py FOLDER` with
FreeCAD for each coarse CAD model and save stdout as area.log. The unsupported
low trial fails the insert envelope check. Run open_results.py to collate.
The near-seam count measures airborne droplets entering R73.5–75.5 mm,
Z1.5–4.2 mm. Pressure samples use fluid cells in the windward 90-degree
sector at R74–77 mm and the layer nearest Z3.9 mm. Neither is a seal leak test.

### Editable one-piece curb section

The current design/Vent.FCStd has a native CurbProfile sketch feeding a 360°
revolution. The integral upper curve runs from the lower lobe to the crest.
Only the mounting core and insert bores are separate features. To recreate the
two directly authored trials, use the open-study Base.FCStd from d17d806 and
run native_curb.py with the lip extension (0 or 1.5 mm) and output folder.
Use the preceding open-study wind and intake settings at both spacings. Count
direct upper impacts over R65–75 mm for both profiles so the wider tip is
included. Save the --spray --seam-report --crest-radius 75 output to
full-crest.csv. Save weather_area.py output to verified-area.log, then run
native_results.py. The 1.5 mm extension fails the sampled area requirement.
