# Camper roof vent E — rear-facing chevron cowl

**First build:** one bed intake on a scrap roof panel. The hood normally stays open in rain, when parked and when driving. No mechanism, storm plug, or morning changeover. Water exclusion is a design objective, still to be demonstrated.

## Choice of design

A. Round perimeter hood. Short air path, simple surfaces, easy to wipe. This is the open configuration of revision D. Wind and spray can approach its opening from several directions. It is the simpler alternative for an exhaust.

B. Rear-facing hood with zigzag vanes. This is the printable design in this pack. The closed nose shields the throat. Air entering the broad rear mouth has to change direction between the suspended vanes. Water striking them can drop onto a floor falling away from the throat. A hanging drip ring overlaps a continuous 12.7 mm high curb around the dry opening. Low perimeter gaps let the wet side drain toward whichever edge is downhill. The hood handles bulk droplets; fine mist can follow the air. The solar panel adds shelter and may also concentrate runoff. Keep the mouth clear of mounting rails, cables and neighbouring exhausts.

## Dimensions and fit

1. Assumed flat steel roof: 1 mm skin, 1.5 mm compressed bedding. Hood is **254 × 294 × 22.5 mm installed above the skin**. It extends 115 mm ahead of the hole centre and 179 mm behind. Pan is 242 × 282 mm. The roof bolt circle and template differ from revision D. A corrugated roof needs a measured landing; any saddle and tolerance count toward the 25 mm limit.
2. One Ø134 mm roof aperture and eight Ø5.5 mm bolt holes on a Ø204 mm circle. A4 template: print twice at actual size, rotate one copy 180°, align the marks and check the 100 mm scales in X and Y. Verify the pattern against the actual printed pan on a scrap panel.
3. Fan is centred, serviceable from inside. Its top is 15 mm below outer roof skin; the guard bottom is 45 mm below. Backing ring OD 228 mm. Keep the two cassette fasteners and lead connector accessible through trim.
4. All three units can share one print set and fan footprint. Point every nose forward. For the bed, use low speed and keep the jet away from the sleepers' faces. Place the kitchen exhausts roughly two metres away as planned. Keep the intake and exhaust openings clear of one another's discharge under the panels. Allow separate speed control so cooking boost need not create a draught above the bed.

## Parts for one vent

1. Print DrainingPan, ChevronHood, BackingRing, FanCarrier and ScreenGuard ×1. Mesh: one disc Ø135.4 mm, thin enough for the 0.45 mm recess. Fan: 140 × 140 mm square with 124.5 mm pitch, 27 mm padded depth. Selected [Noctua G2 single fan](https://www.pbtech.co.nz/product/FANNOC1421/NOCTUA-NF-A14X25-G2-PWM-Chromax-Black-Next-Gen-Bla); checked against the [manufacturer's public G2 STEP](https://www.noctua.at/en/products/nf-a14x25-g2-pwm/downloads).
2. Roof: eight M5 low-head through-bolts (roughly 25 mm for this stack), Ø12 mm maximum bonded sealing washers above, flat washers and locking nuts below. Compatible roof bedding around the aperture and the fasteners. Bolt heads plus compressed washers should fit within 4.9 mm above the level seats. Choose actual bolt lengths for the roof stack.
3. Hood: four M3 × 8 flush 90° countersunk screws and four short M3 heat-set inserts in the posts, Ø4.1 mm blind pilots. Cassette: two M4 × 10 thumb screws on 172 mm centres and two short M4 inserts in the backing ring. Fan: four M4 × 35 screws through guard and fan into four short M4 inserts in the carrier. M4 pilots Ø5.6 mm. Test your inserts in a PETG coupon and check screws for bottoming before assembly. Provide a cabin-side quick connector and fused regulated 12 V power.
4. The cover screws are accessed from above; plan access under or by lifting the solar panel for occasional deep cleaning. Everyday screen service is from the cabin.

## Print and assemble

1. STLs are in millimetres and bed orientation. Print one at a time. On the A350 the largest part with a 5 mm brim occupies 264 × 304 mm. Check clips and purge line for your toolhead. Use outdoor-grade light-coloured PETG, your calibrated temperature profile, 0.2 mm layers, five walls and six top/bottom layers as starting settings.
2. Print the roof cover exterior face down. The drip ring, stiffeners, zigzag vanes and skirt then grow straight up from the face, without support between the vanes. The pan rests on its broad flange with posts up. Print the guard mesh pocket up. Inspect the slicer's bridge paths at the carrier's shallow mesh ledge; remove any strings that might reach the blades. Check the large flat prints for curl, and test that water does not seep through the print itself.
3. Orient the nose forward (the chevrons and broad slot go aft). Locate roof bows, wiring and solar hardware. Dry-fit, protect cut steel and bed the pan continuously over the sealing land and around each bolt penetration. Clamp the backing ring evenly. Leave exterior drains free. Install the fixed hood.
4. **Bed intake:** point the fan's airflow arrow into the van. Put the screen into the carrier recess immediately upstream of the fan. The cabin-side guard stays fitted. **Kitchen exhaust:** turn the fan over, point the arrow upward/out, and put the same screen into the guard pocket on the cabin side. Check blade clearance and retain a loose mesh rim with a thin peripheral bead if needed. Assemble the guard, fan and carrier on the bench. Two thumb screws hold the entire module up. For cleaning, power off, disconnect and lower it.
5. First trial: put dry tissue below the dry curb in a scrap-panel mock-up with the intended solar-panel clearance. Try side and rear spray with the intake running and stopped; tilt nose-down and sideways and check that the pan empties. Look for distinct paths: a wet throat means carry-over, wet bolt holes mean a bedding/washer problem. Check open drainage, insert retention and lid flatness after a hot day under the panel. A successful parked spray check is a first screen; high-speed rain performance still requires representative validation before relying on it over bedding. No airflow or rain rating is claimed.

## Files and checks

1. Concepts-and-section.svg and PNG compare the two layouts and show the E centre section. Assembly-E.mp4 shows installation and both fan orientations. Vent-E.FCStd and Vent-E.step contain the five installed housing parts; print/ contains the five closed STLs. The bought fan is excluded from the print set.
2. The checked CAD includes roof skin, fastener envelopes, mating parts, and both fan orientations. The housing has not been physically printed, heat-cycled or road-tested.
3. To regenerate use FreeCAD 1.x Python with build.py. For reference visuals, place the public Noctua STEP in ../reference/ (illustrate.py) or reference/ (build.py). Movie generation needs the exported meshes, NumPy, Pillow, VTK with offscreen OpenGL (EGL), and ffmpeg. Template generation takes standard Python.
