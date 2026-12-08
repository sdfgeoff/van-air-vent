# Van roof vent • revision B

A recessed 140 mm fan exhaust with a manually hinged weather lid. Orient the shield and hinge toward the front of the van. Assembly-B.mp4 shows the sequence; Operating-section.png shows both operating positions. The original taller vent remains a separate design.

## Operating the lid

1. With the van parked and the fan off, support the cabin tab and withdraw the tethered 3 mm index pin. Push the tab up until the **lower hole in the tab** lines up with the keeper. Reinsert the pin through both cheeks and verify retention before powering the fan. The index is 1.4° from closed.
2. For closure, turn the fan off, withdraw the pin, draw the tab down and engage the **upper tab hole**. A continuous gasket seals the Ø206–218 mm curb. The exterior tray remains open to drain. A slit silicone wiper on the dry side of the tab slot closes the insect bypass while allowing travel. Check the wiper with both pin positions.
3. Hinge pin stays fixed during normal use. The operating parts are the lid with its integral tab and the removable locking pin. Use a positively retained pin and tether it. Keep the tab accessible through the interior trim; it reaches about 40 mm below the exterior roof datum, off to the side of the fan. There is no fan/lid interlock.

## Mounting envelope

| Feature | Example flat-roof stack |
|---|---|
| Roof skin / compressed butyl | 1.0 / 1.5 mm |
| Cap / roof opening | Ø296 / Ø206 mm |
| Roof fasteners | 8 × Ø5.6 holes on Ø242 pitch circle at 22.5° + 45° increments |
| Highest housing point closed / open | 17.50 / 24.315 mm above outer skin |
| Fan discharge face / bottom guard | +7.5 / −22.5 mm |
| Optional 5 mm spacer | +2.5 mm fan discharge, −27.5 mm guard |
| Fan frame / bolt pitch | 140 mm square / 124.5 mm square |

The extra opening width lets the padded fan corners pass up into the tray from below. Revision A used a different hole and bolt circle. Transfer and verify the actual printed flange on a scrap coupon before cutting. The roof land must be flat, structurally suitable and clear of bows and wiring. There is only 0.685 mm nominal margin to 25 mm, before profile, print error, gasket/fastener variation or vibration. Measure actual clearance to the solar assembly and allow for panel flex. A shaped roof saddle requires a new height check.

The open front is deliberately sheltered. The rear edge rises about 6.8 mm; the seal itself sees less lift. With a 2 mm uncompressed gasket and 1.5 mm shut gasket thickness, a first-order estimate at the mid-radius of the curb gives about 18 cm² free area around the open gasket before other losses (2π × 106 mm × [131 mm × sin(1.4°) − 0.5 mm]). This is the main compromise of the hinged design. Fan-height adjustment changes discharge clearance; it does not increase curb area. Test delivered airflow against your ventilation target with the mesh, solar panel and make-up air opening represented.

## Parts and hardware

1. Print TrayAndFanSeat, RoofBackingRing, CabinKeeper, ScreenGuard and WeatherLid once each. Print Optional5mmSpacer only to test the lower position; it goes between fan and tray. STEP files show the high position. Roof skin, hardware, bought fan and soft seals are assembly references and are excluded from the printable set.
2. Use the single [Noctua NF-A14x25 G2 PWM chromax.black at PB Tech](https://www.pbtech.co.nz/product/FANNOC1421/NOCTUA-NF-A14X25-G2-PWM-Chromax-Black-Next-Gen-Bla). Fit was checked with Noctua's [padded G2 reference STEP](https://www.noctua.at/en/products/nf-a14x25-g2-pwm/downloads). Route the lead on the cabin side, clear of blades and latch. Use a fused, regulated 12 V supply suitable for the fan and the vehicle's charging voltage.
3. Eight stainless M5 roof bolts with bonded sealing washers ≤12 mm OD, washers below and locking nuts. Select lengths for actual stack, typically about 18–20 mm here; use low heads and check closing clearance. Bed the whole sealing land around the cutout and every bolt in roof-compatible butyl. Protect cut metal and seal exposed fixings.
4. Six short M4 heat-set inserts for Ø5.6 mm pilot bores 5.15 mm deep in the tray; select actual inserts and coupon-test their fit. Fan and guard take four M4 × 35 screws at standard height or × 40 with spacer. Keeper takes two M4 × 8 screws. Check actual screw engagement and bottoming.
5. Smooth Ø4 mm stainless hinge pin through the three Ø4.24 mm knuckles, 52 mm outside-cheek span. Use a suitable retained clevis pin, typically around 55 mm grip; confirm head/retainer fits the wet tray and stays below the lid envelope. Install and retain while the module is on the bench if access is limited. Side tool holes in the skirt and shield align in the closed position. Cabin keeper takes a positively retained Ø3 mm stainless pin with roughly 21–23 mm grip; cheeks span 20 mm. Tether it. Hand-finish the horizontal holes to a sliding fit if needed.
6. Use a continuous 2 mm soft, closed-cell EPDM gasket ring, Ø218 mm OD × Ø206 mm ID, on the curb (1.5 mm modeled compressed). Check even compression using transfer chalk. Keep the outer drainage edge clear. Use a Ø135.4 mm insect-mesh disc, up to 0.45 mm thick at its rim, in the guard pocket. Fit a slit silicone sheet to the cabin face of the slot, around the operating tab and above the keeper cheeks, with no adhesive on the tab. Confirm the pin engages without force.

## PETG and verification

1. All STLs are mm and already in print orientation. Use the stock A350 single-extrusion plate; largest part is 296 × 296 mm (306 × 306 with a 5 mm brim). Start with 0.2 mm layers, five walls, six top/bottom layers and 35% infill. Prefer light-coloured outdoor-rated PETG. Verify the actual toolhead profile, clips, temperatures and support preview.
2. Print lid top face down; support the hinge bore where needed. Tray prints flange down; use removable support under the recessed fan seat and hinge knuckles. Keeper prints mounting feet down, with horizontal pin bores. ScreenGuard prints mesh recess up. Remove all support, deburr hinge, clean the seal ledge and check flatness.
3. CAD checks cover individual closed solids and meshes, five sampled lid positions, pin alignment at both ends, and manufacturer fan clearance at both heights. These checks do not establish stiffness, seal pressure, heat resistance, road-load retention, airflow or weatherproofing.
4. Bench test on representative roof material: verify full gasket witness and installed height, measure airflow/noise, spray from front/side/rear with the vehicle parked at different slopes, check for dry paper in the throat, and cycle the latch. Heat-soak under a mock panel and recheck PETG tab, hinge, gasket, insert retention and wind-load resistance before road use. Stop if the tab holes oval, the lid bows, or a pin can disengage.

## Editing

Vent-B.FCStd contains the closed assembly. Vent-B-closed.step and Vent-B-open.step are solid exports for either position. build.py regenerates the parts using FreeCAD 1.x's Python environment. For the optional fan fit check and movie, download and extract the standard Noctua G2 .stp into reference/ before running build.py. movie.py needs Python, Pillow, NumPy, ffmpeg and the FreeCAD mesh exports.
