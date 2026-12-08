# Revision S · cabin-screened roof vent

Four PETG parts per vent: one-piece lid and fairing, curb, internal mount, and combined guard/screen frame. The screen comes away from inside the cabin. There is no separate fairing tip, wire guard or loose countersunk seat.

## 1. Fit and geometry

The square Noctua NF-A12x25 G2 PWM uses 105 mm mounting pitch and measures 27 mm thick with its supplied corner pads. Reverse the fan for exhaust. The exterior is 30 mm high above the nominal roof datum. The lid is approximately Ø178 mm and the flange Ø146 mm. Keep the Ø100 mm roof cut and eight Ø5 holes on Ø125 PCD. Verify both rulers on Fit-S.pdf at actual size. The nominal roof stack is 1 mm sheet and 1.5 mm compressed bedding.

The lid has an 8 × 8 mm, 45° shoulder between rounded transitions. Its drip edge remains at r84/z11.50, the curb crest at r72/z15.87. The resulting straight sightline rises 20°. The lip clears modelled 7 mm roof ridges by 4.5 mm. The wet curb face now has about 1.7 mm radial undercut. These geometric features require rain testing with the actual roof and solar-panel spacing.

The four tapered lid pilots and integral fairing locate above the fan. Blind M4 inserts carry the lid loads. Screwdriver access is through the roof opening with fan and guard removed. Lid release is from inside; lifting the lid still requires exterior access.

## 2. Print and try the small pieces

1. Print one copy of each STL in print/. Units are millimetres; all are bed-oriented. The lid prints crown down with the spike growing inward from the canopy. The guard prints mesh-face down to support the grille ribs. Preview the spline groove, counterbores and rounded outer shoulder in the slicer. Clear strings and any first-layer flare from the groove before fitting the mesh.
2. Starting PETG settings for a 0.4 mm nozzle: 0.2 mm layers, five perimeters, at least six solid top/bottom layers. Use solid fill at the ear roots, screw bosses and clamp lands. A brim can help larger parts remain flat. Inspect the lid skin for pinholes.
3. Print fit-sample/SplineGroove.stl first. Press a scrap of the intended 304 screen into its 3.0 mm wide, 3.25 mm deep channel with a short length of nominal Ø3 mm soft spline. Test insertion, edge pull and removal before cutting full discs. Stainless mesh is less compliant than fibreglass. Select spline softness/diameter to suit the printed slot and real weave. If forcing the spline cuts wires or cracks the retaining lip, stop and adjust the fit.
4. The two other fit samples reproduce a curb ear and matching lid boss. Fit a short M4 insert, run one M4 × 16 screw from below, and test repeated assembly, seating and pull-out on your print before committing to the housing. Check the grille resists hand pressure with the fan disconnected. Guard stiffness, PETG creep, heat cycling and vibration retention need physical testing.

## 3. Installation

1. Fit 16 short M4 × 4 heat-set inserts suited to Ø5.7 mm bores: eight in the curb underside, four in the lid's underside bosses and four in the fan mount. Seat lid inserts at the floor of the pilot recess.
2. Protect cut metal and bed all eight roof penetrations and the whole curb flange. Clamp curb and mount up from below with eight M4 × 16 countersunk screws. Check head seating and engagement on matching scrap first. Leave the outward-draining wet face clear.
3. Lower the one-piece lid onto the four tapered pilots. Hold down, start the four M4 × 16 by hand from inside, then snug evenly. The fairing needs no fastener.
4. Start with a plain Ø148 mm mesh disc. Lay it on the flat cabin face of the guard and work soft spline evenly into the circular groove. Avoid excess tension or buckling. Trim the stainless edge outside the spline, tuck away sharp ends and keep all four screw recesses clear. The printed rings and spokes sit between the mesh and blades.
5. Fit the perimeter gasket to the guard rim. Position the padded fan and guard, route the cable through the open-sided slot, seal around it, and install the four M4 × 35 screws. The four guard pads bear on the fan corners. The guard rim should meet the mount with the soft gasket compressed to approximately 1 mm. Inspect for continuous contact and insect bypass. Rotate the unpowered fan by hand and check the mesh/guard cannot deflect into the blades.
6. For cleaning, disconnect power, support the fan, and undo the four shared fan/guard screws. Replace mesh or vacuum the fan, throat and curb as needed. The intake fan is upstream of the mesh and can collect insects; the roof bedding need not be disturbed.

## 4. Area and verification

For square openings 0.70 mm across and wire 0.15 mm thick, the nominal open fraction is (0.70 / 0.85)² = 67.82%. A mesh count of 30 per inch is consistent within rounding. The model gives 62.38 cm² for the grille and mesh together at their own plane, or 53.85 cm² if an additional Ø48 hub shadow is excluded. A straight-through projection additionally limited to the Ø112 fan throat gives 42.75 cm². The mesh sits 13 mm ahead of the near pad face; the intervening space lets air turn between planes. The measurements exclude blade blockage, motor-support struts and aerodynamic losses. They do not establish a delivered airflow rate.

The smallest sampled exterior/duct passage is about 51.1 cm². See verify.log for individual axial, radial and inclined sections. The digital checks cover nominal fastener/driver access, roof insert wall and blind-end cover, rotor-area clearance with both fan orientations, and static roof ridge clearance. There is no physical rain, flow, guard-deflection or strength test yet.

Vent-S.FCStd and Vent-S.step hold the four installed housing solids. The roof, woven mesh, fan and screws are references in the section and animation. The editable generation scripts use FreeCAD Python; place Noctua's public NF-A12x25 G2 STEP file in ../reference/120mm/ if regenerating. The STL and STEP files open directly.
