# Editing the vent in Part Design

Open **Vent.FCStd** and select the **Part Design** workbench. Each printed part
is a Body in its installed position. Expand a Body and double-click a sketch or
feature to edit it. Close the sketch and recompute to update the part.

| Body | Where to edit |
| --- | --- |
| Roof curb | **Revolve rain wall → Rain channel, crest and mesh seat**. Sketch X is radius and Y is height above the roof, in mm. Double-click the named radius constraints (LowerLobeRadius, OuterCrestRadius, CrestTipRadius) to adjust the channel or lip. The mounting core has a separate section. Four loft sections define the mounting ear; a polar pattern repeats it four times. |
| Lid | **Revolve lid shell → Crown and centre fairing section** controls the shell and inner air guide. A separate revolution and polar pattern form the insert bosses. |
| Mesh retaining ring | Radial section under **Revolve mesh ring**. |
| Central fairing tip | Radial section under **Revolve fairing tip**, including the centre screw seat. |
| Interior clamping plate | Plate pad, collar, and **Tapered throat** groove. Separate hole and pocket features define the roof countersinks and fan insert pockets. |
| Cabin fan guard | Frame pad, fan aperture, spokes, concentric ribs, and fan screw countersinks. |

**Mounting dimensions → FanHoleSpacing** sets the square screw pattern for both
cabin parts (105 mm as drawn). The roof pattern and lid attachments have their
own sketches. Export the assembly as described in the [project README](../README.md).

## Per-vent bill of materials

| Item | Quantity |
| --- | ---: |
| PETG curb, lid, retaining ring, fairing tip, internal mount and screen guard | 1 each |
| 120 mm Noctua NF-A12x25 G2 PWM with fan pads | 1 |
| 30-mesh 304 stainless disc, Ø140.9 mm, 0.15 mm wire | 1 |
| M4 × 16 countersunk screws (eight roof, four lid, one tip) | 13 |
| M4 × 35 countersunk fan screws | 4 |
| Short M4 × 4 mm heat-set inserts for Ø5.7 mm pilots | 17 |

The assembly also uses adhesive for the mesh ring, roof bedding, cut-edge protection and a regulated 12 V fan supply/control. The screw lengths assume the nominal roof and bedding thickness.

Install the inserts. Fit the mesh on the curb and bond the retaining ring, leaving the screw passages clear. Install the lid with four screws from below, then the fairing tip with its centre screw. Bed the completed outside assembly on the roof. Clamp it through the internal mount, then install the fan and cabin guard. The six print meshes are exported in bed orientation. Check physical fit, water ingress and rotor clearance on the prototype.

The [120 mm fan STEP](reference/NF-A12x25_G2_Public-CAD.stp) is the mounting reference for the current assembly. The [140 mm fan STEP](reference/NF-A14x25_G2_Public-CAD.stp) belongs to the earlier prototype. Both downloads include the same [manufacturer notes](reference/Noctua.txt). The simulator uses an annular fan model.

## SolidCraft

Open **Vent.sc** for all six printable parts. Each body is built at its own
mounting or seating face. The named Move feature following its last modeling
operation places the finished body in the assembly. For example, **Bed curb on
roof** places the underside of the curb at the installed bedding height.

**SeatHeight** is the height from the underside of the curb to the mesh bed
(12.75 mm). It sets the curb seat and ear support height. The ring and lid sit
one compressed mesh thickness (**MeshAllowance**) above that bed. The fairing
tip seats underneath it. Changing the seat height moves these three finished
bodies together. Changing **BeddingHeight** moves all four exterior bodies.
The nominal lid top is 30 mm above the roof; check that envelope after a stack
height change.

Use the shared parameters for the roof opening, screw patterns, insert fit,
mesh seat, ring clearance, hub and lid-to-crest fit. **RainOverlap** is the
nominal vertical overlap at 0.30 mm compressed mesh thickness. **DripSetback**
locates the drip edge radially relative to **CrestDiameter**.

Edit part-specific dimensions on the sketch itself. For the channel and crest
radii, open **Continuous curb and rain channel**. For crown thickness, skirt
radius and outer bend, open **Crown and centre fairing section**. The sketches
use radius, tangency, alignment and dimensional constraints.

The SolidCraft and FreeCAD designs are independent. The existing CFD exporter
reads the FreeCAD file. The SolidCraft rain channel and fairing are revised
profiles, so earlier simulation results describe a different geometry.
