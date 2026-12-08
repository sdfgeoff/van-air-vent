# Revision Q camper roof vent

Print one of each housing part and four copies of FanSeat-x4.stl per vent. For three vents use the shopping quantities in BOM-Q.md. Geometry is in millimetres.

1. Print the two fit-sample pieces first. Seat one M4 × 4 short heat-set insert in the upper curb bore and trial-fit the lid with one M4 × 16 90° countersunk screw and a piece of screen. Inspect the blind web and seating after inserting a second insert from below.
2. Fit the remaining inserts flush. Each curb foot takes one insert from above and one from below. The blind bores leave a nominal 1.4 mm web between them. Four inserts enter the internal mount from the fan side. The lid has one insert in the centre.
3. Check Fit-Q.pdf at actual size against the print. The roof pattern is a Ø100 opening plus eight Ø5 holes on a Ø125 pitch circle. On a scrap roof stack, confirm the countersunk roof heads seat flush or slightly recessed. The nominal 1 mm sheet and 1.5 mm compressed bedding give about 3.8 mm roof screw engagement. Thicker or thinner stacks change engagement and tip clearance.
4. Protect cut edges, bed the curb and all penetrations, and clamp the roof between curb and mount using eight M4 × 16 countersunk screws from below. Keep the outside drain passages open.
5. Cut the mesh using Screen-Q.pdf. Trap it between the fairing halves with one M4 × 16 90° countersunk screw from below. Lower the lid onto the curb stops, then secure with eight M4 × 16 90° countersunk screws from above.
6. Fit the padded fan and cabin-side guard using four M4 × 35 90° countersunk screws. The fan occupies 27 mm. Place a printed countersunk seat under each screw head, flat face against the guard lug. The 2.5 mm seat plus a nominal 1.5 mm lug gives a 4 mm stack and 4 mm engagement. Verify the guard dimensions before assembly. Match the fan airflow arrow to the intended intake/exhaust direction.
7. The tallest exterior surface is 29 mm above the nominal roof. The geometry and screw clearances have been checked digitally. Validate insert fit, roof-stack engagement and rain sealing on a prototype.

The curb, internal mount and screen pattern carry over from P. Q changes the lid and fairing tip and adds the four guard seats.

To regenerate the source CAD or run checks.py, put Noctua's NF-A14x25 G2 public STEP model in ../reference/ and run from this directory with FreeCAD's Python modules available. The supplied STEP and STL files are ready to open directly.

## Rain overlap and outlet area

The curb crest stays 13.4 mm above the roof. The lid edge drops from 12.0 to 10.5 mm, giving 2.9 mm of vertical overlap. With 7 mm roof ridges this leaves 3.5 mm of static clearance. Confirm the actual ridges and bedding thickness on the van.

Around the inner crest (radius 51 mm) the gross radial flow window is about 41 cm². Raising the crest 1.5 mm at the same radius would reduce this to about 36 cm². Lowering the outer edge instead reduces the outlet at radius 88.6 mm from 54.3 to 45.9 cm² after allowance for the roof ridges. These geometric areas exclude mesh resistance and turning losses. Rain ingress and installed airflow have not been tested.
