# Revision R · sealed mushroom vent

This is a printable PETG prototype for a Snapmaker A350. The lid is a continuous shell. Four M4 screws inserted from the cabin pull its blind bosses onto locating ears moulded into the curb. The separate eight-screw roof clamp stays bedded when the lid is removed.

## 1. Geometry and interfaces

| Item | Nominal geometry |
|---|---|
| Roof | Ø100 opening; eight Ø5 holes equally spaced on Ø125 PCD. Model assumes 1 mm metal, 1.5 mm compressed bedding. |
| Exterior | Ø146 curb flange; Ø170.8 lid; 30 mm above flat roof. Actual bedding and roof shape affect the installed height. |
| Rain path | Rolled drip edge r84 at z11.50; curb crest r72 at z15.87. The 4.37 mm rise over 12 mm gives 20.0°. Static clearance above a 7 mm ridge is 4.5 mm. |
| Four lid screws | Ø85 pitch circle; straight driver access through roof cut after fan/guard removal. Ø7.6 mm driver shaft checked. |
| Fan | Square Noctua NF-A12x25 G2 PWM; 105 × 105 mm hole spacing. Keep the corner pads. Orient the arrow for intake or exhaust. |
| Mesh | Ø143.6 mm; four Ø10.9 locating holes on Ø85 PCD and one Ø4.5 centre hole. Design gap 0.25 mm compressed. |

The collar on each ear carries the screw preload against the lid boss. The tapered pilot enters a locating recess before the screw engages. The bosses have a Ø12.8 mm body and a 3 mm radius at the canopy. The four heat-set insert bores open from below, terminating over 7 mm below the lid top. The curb has broad, lofted ear roots and separate reinforced blind roof-insert lands.

## 2. Print and fit

1. Start with fit-sample/Lid.stl and fit-sample/Curb.stl. These are crops of the actual joint, in the production orientations. Use the same PETG, walls, nozzle and insert tool as the full parts. Install a short M4 insert in the lid sector and trial-fit a piece of screen and one M4 × 16. Test seating, pull and repeated removal on this sample. Check for whitening, layer separation, insert rotation and permanent movement.
2. Print one Lid, Curb, InternalMount and FairingTip, and four FanSeat-x4 pieces from print/. Millimetres. All STLs are closed and already oriented on z=0. Print the lid on its broad flat exterior crown, the curb on its bedding flange, and the fairing tip on its flat mesh face. The largest part spans 170.8 mm. Use a brim if your PETG lifts at the edge of broad parts.
3. A starting PETG slicer setup is a 0.4 mm nozzle, 0.2 mm layers, five perimeters and at least six solid top/bottom layers. Use locally solid fill around ear roots, insert bosses and clamp lands. Preview the curl, outside corner of the inverted crown, screw pockets and other overhangs; use removable local supports if your sample sags. Keep support scars off pilot fits and bedding faces. Inspect the solid crown for pinholes.
4. Use M4 × 4 short inserts intended for Ø5.7 mm pilots. Fit eight into the curb from below, four into the lid perimeter bosses from below, one into the lid centre from below, and four into the internal mount from the fan side. In the perimeter bosses seat the insert at the bottom of the shallow locating recess. Leave the tapered pilot socket free.
5. Use the A4 templates at actual size and measure both 100 mm check lines. Dry-fit on a scrap roof stack before drilling the van. Trial-install the driver at all four lid positions with the internal mount in place.

## 3. Assembly and service

1. Protect the cut metal. Bed the entire curb flange and all eight roof penetrations. Clamp the internal mount and curb with eight M4 × 16 from below. Check the heads seat flush; leave the outer pan and drainage routes clear.
2. On the bench align the flyscreen between the fairing halves and install the centre M4 × 16. Keep the four perimeter holes aligned with the bosses. Put a thin removable screen bedding bead along the curb's upper annular seat if needed to exclude insects; avoid the pilot holes and the wet outer face.
3. Lower the lid onto the four tapered pilots. The screen passes over the collars, and the bosses bear against them. Hold the lid down while starting the four M4 × 16 screws from below. Start all four by hand before tightening evenly. Use a magnetic bit if useful. Ensure the screen sits flat around the crest. The lid can be released from the cabin; lifting it off still needs exterior clearance beneath the solar panel.
4. Install the padded fan, cabin-side wire guard and printed seats using four M4 × 35 screws. Put each seat's flat face against the guard lug. Nominal lug thickness is 1.5 mm. Check screw engagement, guard clearance and fan rotation both before and after tightening.
5. Pull-test the mounted prototype, check after thermal cycling, and test windblown spray on scrap with fan off and at full intake before vehicle installation. PETG pull-out strength, creep, vehicle retention, water ingress and installed airflow remain unmeasured.

## 4. Files and verification

Vent-R.FCStd and Vent-R.step contain the four main housing solids and four guard seats in their installed positions. Section-R.svg is cut from the assembled CAD; Assembly-R.mp4 shows the assembly order. The purchased wire guard is represented by its lug stack in the fit assumptions and omitted from the animation.

build.py and seats.py regenerate the models, verify.py checks fasteners, driver access and flow sections, hardware_view.py supplies the animation hardware, outputs.py exports the section and fit sample, and templates.py and movie.py produce the remaining outputs. Run from this directory with FreeCAD's Python modules available. Put the manufacturer's NF-A12x25 G2 public STEP model in ../reference/120mm/ to rebuild. CAD/STLs in the pack are ready to open directly.

verify.log records axial, radial, annular and inclined sampled sections. The ridge allowance assumes 7 mm shoulders starting 77.5 mm from centre. The smallest of the reported passage samples is approximately 50.7 cm² at the downward turn. The reported areas are geometric; mesh, boundary layers and turns add pressure loss. The screen-plane entry reports exposed gross screen before its wire open fraction. A 50% open mesh provides about 68 cm² at that plane. The pressure drop and pickup of spray require a physical test.
