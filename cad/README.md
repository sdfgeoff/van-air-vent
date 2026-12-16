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

Open **Vent.sc** for the six installed printable parts. Start with the named
parameters. **RoofOpening** sizes both ends of the roof interface.
**RoofBoltCircle** places the eight clamp screws, curb pilots and insert lands.
**FanHoleSpacing** sets the shared cabin fan mount pattern.

The **Continuous curb and rain channel** sketch revolves the complete curb.
**UndercutDepth** measures inward from the flange rim to the deepest point of
the channel. **ChannelRadius** rounds the channel, and **CrestRadius** controls
the turn up to the lip. **Cut mesh retainer seat** cuts a separate rebate.
**SeatOuterDiameter**, **RingRadialClearance**, **RingWidth** and
**MeshAllowance** set the ring fit. **SeatDepth** measures down from the crest
to the mesh bed.

**RainOverlap** measures vertically from the drip edge to the crest (4.37 mm).
**DripSetback** measures radially from the crest to the lowest point of the
rounded drip edge (11.8 mm). These drive the skirt bottom and lid diameter.
**LidBoltCircle** locates the four bosses, matching pilots and ear fasteners.
**FanFaceToTip** sets the axial gap from the fan mounting face to the fairing.
It is 4 mm at nominal assembly, before any recess of the actual rotor.

The sketches use dimensional and geometric constraints. The sketch origins
are the built-in SolidCraft datums. Every other sketch point is unfixed.

The lid's **ShellThickness** measures from its outer crown to the underside.
**SkirtThickness** sets the wall at the rim. **FairingDiameter** controls the
hub guide on both sides of the mesh. Each mounting-ear loft section is an ellipse.

The SolidCraft and FreeCAD designs are independent. The existing CFD exporter
reads the FreeCAD file. The SolidCraft rain channel and fairing are revised
profiles, so earlier simulation results describe a different geometry.
