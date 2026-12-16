# Camper roof vent

The current editable assembly is [design/Vent.FCStd](design/Vent.FCStd). Edit this file in place and use Git history for earlier versions. [FreeCAD editing notes](design/README.md)

## Original 140 mm flat-roof prototype (historical)

Start with Assembly.mp4. Print one of each STL in millimetres. RoofVent.step contains the five installed housing parts. RoofVent.FCStd has an individually selectable solid for each. Edit dimensions in build.py and regenerate to change the design.

## Fit and geometry

1. Selected fan: single Noctua NF-A14x25 G2 PWM chromax.black, PB Tech FANNOC1421. Frame 140 × 140 × 25 mm nominal, 27 mm with pads, four mounting holes on 124.5 mm centres. The assembly uses Noctua's public standard-colour G2 STEP for the mounting geometry and animation. The check includes pads; the flexible lead and plug need a physical routing check. [PB Tech listing](https://www.pbtech.co.nz/product/FANNOC1421/NOCTUA-NF-A14X25-G2-PWM-Chromax-Black-Next-Gen-Bla) • [Noctua CAD download](https://www.noctua.at/en/products/nf-a14x25-g2-pwm/downloads)
2. The cap is Ø296 mm. Its upper face is 22 mm above the tray's bedding face. At 1.5 mm compressed bedding the exterior rise is 23.5 mm. Use flush cap screws. Count any rib adapter, roof crown, tolerance and cap deflection in your 25 mm limit. Leave separate clearance to the solar panel, cables and flexing mounts.
3. The supplied flat interface assumes 1 mm rigid roof skin and direct access beneath it. Tray Ø278 mm, roof aperture Ø180 mm, eight Ø5.6 mm through-holes on a Ø212 mm pitch circle at 22.5° + 45° increments. Locate the holes from a printed tray on a scrap panel. Check the actual van for roof bows, corrugations, wiring, insulation and headliner before choosing a location. Hold off cutting until the trial passes. A ribbed mounting land needs a measured saddle or a different location. The roof-side sealing face must have continuous support.
4. Reducer flange Ø234 mm. Allow about 67 mm below the underside of the roof for the open guard and 79 mm with the shutoff cup. Leave working space around and below it for long screws, wiring and removal. The closed cup surrounds the entire fan, guard and cable entry. Independent screws allow closure without disturbing the fan.
5. Exhaust air crosses the Ø180 mm dry curb, passes under the cap baffle and escapes under the outer skirt. The wet tray drops 2.3 mm over 46 mm to an open perimeter. The narrowest annular flow area is about 40 cm² before local obstructions, so free-air fan ratings greatly overstate what can be assumed here. Provide a separate make-up air opening. Measure delivered flow in the assembled mock-up with the solar-panel gap reproduced.

## Bill of materials

1. One selected 12 V fan, lead extension if needed, and a fused regulated 12 V supply suitable for the van's charging voltage. The standard G2 maximum is 13.2 V. A physical off switch is useful when fitting the cup. [Fan specifications](https://www.noctua.at/en/products/nf-a14x25-g2-pwm/specifications)
2. Eight stainless M5 through-bolts, nominal M5 × 18–20 for the example stack, eight bonded sealing washers (max OD 12 mm), eight interior plain washers and locknuts. Select actual length on the mock-up for full locknut engagement. Continuous roof-compatible butyl strip or sheet around the aperture and every bolt. Use compatible exterior sealant on exposed penetrations and protect bare metal. [RV flange bedding reference](https://library.maxxair.com/wp-content/uploads/2023/03/03_australian-maxxfan-maxxfan-plus-installation-instructions.pdf)
3. Four M3 × 8 flush 90-degree flat-head screws and four short M3 heat-set inserts for the cap posts. Eight short M4 inserts in the cabin reducer, four M4 × 35 screws for the guard/fan and four M4 × 8 low-profile socket screws for the cup. Blind bores are Ø4.1 × 6.1 mm for M3 and Ø5.6 × 5.7 mm for M4. Match insert supplier pilot guidance; print a hole test in the same PETG, or change the bore diameters. Verify engagement and bottoming before final tightening. Hardware in the movie is schematic.
4. One Ø135.4 mm disc of insect mesh, up to 0.45 mm thick at the edge. The guard pocket captures it against the fan frame. Add a thin retaining bead on the pocket perimeter if your mesh sits loose. Keep strands and adhesive clear of blades. A sealed split grommet fitting a Ø15 mm hole and 7 mm flange, matched to the actual lead. Check the plug passes or depin the connector before assembly.
5. Closed-cell EPDM ring, approximately Ø215.6 mm OD × Ø206.4 mm ID for the cup rim; aim for 1 mm compressed. Attach to the rim and verify a continuous contact imprint. The cable runs out through the reducer port inside this seal and then into the cabin.

## Printing in PETG

1. STLs are pre-oriented at bed Z = 0. Print individually. Largest footprint is 296 × 296 mm, or 306 × 306 with a 5 mm brim. Check the usable bed in your A350 toolhead profile, including purge lines and clips. [Snapmaker dimensions and PETG support](https://www.snapmaker.com/en/snapmaker-2/specs-at/)
2. Start with a 0.4 mm nozzle, 0.2 mm layers, 5 perimeters, 6 top/bottom layers and 35% infill. Use the filament maker's temperatures and a calibrated PETG profile. A light-coloured UV-stabilised grade is preferable on the roof. Inspect each layer preview. No G-code is supplied.
3. RainTray prints flat with posts up. DripCap prints exterior face down and its ribs, baffle and skirt up. ScreenGuard prints with the mesh pocket up. CabinReducer presents the fan flange to the bed; support the underside of the upper clamping flange. StormCup prints closed face down; support the four projecting screw ears. Keep support out of the insert sockets. Before fitting, check printed rings for warping, porosity and screw-seat damage.

## Assembly and acceptance

1. Heat-set inserts first, square and flush. Check the fan and guard with the selected screws. Check cap screw heads and cap seating at each post. Test printed tray watertightness independently on blotting paper.
2. On a coupon matching the roof, bed the tray, clamp the reducer beneath and tighten the eight sealed M5 fixings evenly. Leave the perimeter drain open. Attach the removable cap to its posts.
3. Route the fan lead through the reducer port and seal it. Orient the airflow arrow toward the roof. Fit the mesh to the guard and screw guard and fan to the reducer. Check blade clearance and measure current and exhaust flow.
4. With the fan switched off, attach the solid cup from below for driving or washing. Remove it entirely before running the fan. It does not interlock electrically. Verify cup and wiring seals with the fan isolated.
5. Test fan on/off, parked slopes, pooling, sideways spray from multiple directions and vibration with the actual panel gap. Also test closure leakage and heat soak with the cap mounted under the panel. Recheck PETG creep, gasket compression and screw retention after heat cycling. The roof seal, wind loads, heat durability, storm closure and delivered flow have not been physically tested.

## Rebuilding

Run build.py from the project directory in FreeCAD 1.x's Python environment with Part, MeshPart and Mesh available. The archive supplies the printable and exchange files directly. For the optional fan visual, download Noctua's STEP and put the extracted .stp under reference/ before running the script. The purchased fan is excluded from the print set. Assembly.mp4 is the finished installation video.
