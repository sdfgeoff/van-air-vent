# Revision U · intake with bonded curb screen

This intake variant fits the Ø100 mm roof opening and eight Ø5 mm holes on Ø125 PCD. The outlet can keep the revision T lid and S curb. U reuses the S/T internal mount, 120 mm padded Noctua NF-A12x25 G2 PWM, and rigid cabin guard. Fit the intake guard bare. Print the U lid, curb, fairing tip and two screen rings as a matched set.

## Carrier and printed parts

The mesh lies on a flat lower ring. A bevelled upper ring sandwiches its outer 3.75 mm. The mesh bonds through its openings between the rings. The lower ring has OD 141.3 mm and ID 133.4 mm. A Ø141.9 mm locating recess in the curb gives 0.3 mm nominal radial clearance. The rings rest in this recess dry. The centre screw holds the mesh between fairing halves and retains the carrier on the lid during removal. Four lid screws pass directly through the mesh; their bosses and the curb ears sandwich the wire locally. The roof flange still requires normal bedding.

Print each STL in print/ once for a new intake. Files are in mm and bed-oriented. Print the upper and lower ring flat and the lid crown-down. The dimensions assume about 0.30 mm finished woven thickness (two 0.15 mm wires). Measure actual cloth before bonding. The PETG rings are thin: let them cool flat, clear first-layer flare and dry-fit the ring pair and mesh in the curb recess. Try the BondTrial ring sectors with your chosen adhesive, real mesh and PETG before a full print. BondTrial-Curb reproduces the seat. Check bond strength, temperature resistance and wet adhesion after full cure.

## Intake BOM, per vent

| Item | Quantity |
|---|---:|
| Printed lid, curb, fairing tip, upper ring, lower ring, internal mount, cabin guard | 1 each |
| Noctua NF-A12x25 G2 PWM, 120 mm, 12 V, with its corner pads | 1 |
| 304 stainless mesh, 30 mesh, 0.15 mm wire, nominal 0.70 mm aperture | 1 disc Ø140.9 mm |
| Adhesive compatible with the actual PETG and stainless wire | 1 continuous annular bond |
| M4 × 16 mm stainless DIN 7991 countersunk, Ø8 mm head | 13 (8 roof, 4 lid, 1 tip) |
| M4 × 35 mm stainless, same head | 4 (fan and guard) |
| M4 × 4 mm short heat-set inserts for Ø5.7 mm pilot | 17 (8 curb, 5 lid, 4 mount) |
| Roof-compatible bedding, cut-edge protection, regulated 12 V fan supply, fused wiring and PWM control | As required for installation |

## Assembly and cleaning

1. Use Screen-U.pdf at actual size. Cut the Ø140.9 mesh disc and punch five plain Ø4.5 mm holes: one in the centre and four at 90° on Ø85 PCD. A backing board and sacrificial scrap help assess fraying before cutting the final disc.
2. Lay the mesh and rings flat. Use the flat face of the bevelled upper ring against the mesh. Apply a thin, continuous adhesive film within the annular overlap, pressing adhesive through the weave. Lightly fixture flat while it cures. Keep squeeze-out off the locating diameter, the underside seating face and the exposed mesh. Bond the carrier on the bench; no glue is applied to the curb.
3. Fit the M4 inserts into the blind bores. Bed the curb to the prepared roof and fit the internal mount with the eight M4 × 16 screws from below. The nominal roof stack is 1 mm sheet with 1.5 mm compressed bedding. Verify the clamp on matching scrap before drilling the van.
4. With the lid crown down, position the cured screen carrier so the bevel faces the lid. Align all five holes with the bosses; temporarily use two opposite M4 screws as alignment pins. Fit the separate fairing tip from below the mesh using its M4 × 16 centre screw. Remove the alignment screws, then lower the assembly onto the curb. The attached screen carrier settles into its recess.
5. Start the four M4 × 16 lid screws through the ears and mesh from the cabin. Tighten evenly until seated. Check that no stray strands catch a screw and that the carrier stays flat around the crest. Fit the fan with its airflow arrow pointing into the cabin and install the bare rigid guard with four M4 × 35 screws.
6. To clean, support the fan and disconnect it, remove guard and fan, release the four lid screws and lift the lid from outside. The screen lifts with the lid, leaving the roof clamp undisturbed. Undo the centre screw on the bench to remove the complete bonded screen. The assembly sequence is illustrated in Assembly-U.mp4.

## Checks and files

Nominal exterior dimensions are Ø170.8 mm and 30 mm above the flat roof. The rain sightline is 20° with 4.5 mm static lid clearance above 7 mm roof ridges. The smallest sampled duct section is 50.66 cm². At the screen plane 122.61 cm² is exposed after subtracting the fairing, ears and carrier. Multiplying by the nominal 67.82% mesh open fraction gives 83.15 cm². These geometric areas do not measure pressure drop, installed airflow or rain ingress.

All seven printed solids and meshes were checked, along with screw clearances, access with the fan removed, and both fan orientations against Noctua's STEP. Verify bonding, printed-joint strength and rain resistance physically before vehicle installation.

Vent-U.FCStd and Vent-U.step contain all seven printed parts in assembled positions. The woven steel, screws, roof and fan are references in the section and movie. To regenerate, run build.py, verify.py, hardware_view.py and outputs.py with FreeCAD's Python modules, and movie.py with its VTK and FFmpeg dependencies. Place the manufacturer's NF-A12x25 G2 public STEP model in ../reference/120mm/ for regeneration. The exported CAD and STLs open directly.
