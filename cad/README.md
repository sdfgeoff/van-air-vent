# Editing the vent

The current model is **Vent.sc**, edited in the SolidCraft app; see
[SolidCraft](#solidcraft) below. `cad/export.py` exports it for printing and
CFD headlessly, with no app open. **Vent.FCStd** is a legacy FreeCAD copy of
an earlier, independent design, kept for reference.

To edit the legacy FreeCAD copy, open **Vent.FCStd** and select the **Part
Design** workbench. Each printed part is a Body in its installed position.
Expand a Body and double-click a sketch or feature to edit it. Close the
sketch and recompute to update the part.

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
| M4 × 16 countersunk screws (eight roof, one tip) | 9 |
| M4 countersunk lid screws (see fit below) | 4 |
| M4 × 35 countersunk fan screws | 4 |
| Short M4 × 4 mm heat-set inserts for Ø5.7 mm pilots | 17 |

The assembly also uses adhesive for the mesh ring, roof bedding, cut-edge protection and a regulated 12 V fan supply/control. The screw lengths assume the nominal roof and bedding thickness.

For the four lid screws, M4 × 20 is a trial length. With the screw head flush
at the 0.75 mm recess and the insert flush at the 17.5 mm ear seat, it gives
3.25 mm nominal thread engagement. Verify engagement and bottom clearance
against the actual inserts and printed seats before roof installation.

Install the inserts. Fit the mesh on the curb and bond the retaining ring, leaving the screw passages clear. Install the lid with four screws from below, then the fairing tip with its centre screw. Bed the completed outside assembly on the roof. Clamp it through the internal mount, then install the fan and cabin guard. The six print meshes are exported in bed orientation. Check physical fit, water ingress and rotor clearance on the prototype.

The [120 mm fan STEP](reference/NF-A12x25_G2_Public-CAD.stp) is the mounting reference for the current assembly. The [140 mm fan STEP](reference/NF-A14x25_G2_Public-CAD.stp) belongs to the earlier prototype. Both downloads include the same [manufacturer notes](reference/Noctua.txt). The simulator uses an annular fan model.

## SolidCraft

Open **Vent.sc** to inspect the assembly and its rigid joints. Its six printed
parts have separate linked `.scprt` files beside it. The 120 mm reference fan
is a seventh linked component. Edit and save a part, then use **Update Links**
in the assembly and save it. The mesh retaining ring seats on the curb with a
0.25 mm joint offset. The lid seats on the mounting ears and carries the
fairing. Assembly parameters inherited from the earlier single-file design
do not drive the dimensions in those external files.

On the raised-crest branch, the curb mesh seat and ear tops are at 17.5 mm
from the curb underside. The lid crown is at 33.5 mm and the drip edge is at
10.5 mm. Add the actual compressed bedding thickness to these heights for the
installed roof clearance. The nominal 1.5 mm bed gives a 35 mm crown.
The mounting hole pattern and lid diameter are the same as the printed
baseline. The four ear screws pass through 5 mm more material. The roof,
fan and centre screws have the original stack lengths.

Edit part-specific dimensions on the sketch itself. For the channel and crest
radii, open **Continuous curb and rain channel**. For crown thickness, skirt
radius and outer bend, open **Crown and centre fairing section**. The sketches
use radius, tangency, alignment and dimensional constraints.

`cad/export.py` drives `solidcraft-cli` in one headless run: it marks each
part's print face, writes the bed-oriented STLs in `build/assets/print/`, and
writes the whole assembly as a single mesh, `build/assets/installed/Vent.stl`
(plus `Vent.step`), with `meshes.json` for the solver. The design file itself
is never modified. The fan reference geometry in the assembly (impeller, mount
pads, label) is not exported; the solver models the fan as an annular
actuator. Print faces are points in `export.py`; if a design edit moves a face
out from under one, the export fails and the point must be updated (or the
face marked in the app instead).

The SolidCraft rain channel and fairing are revised profiles, and the export
places the curb underside at z=0 rather than the legacy model's z=1.5, so
simulation results produced before this migration describe a different
geometry.

This experiment shifts the curb groove below an inclined annular crest and
extends the lid return toward that crest. The minimum nominal annular area
between the exported profiles is 40.3 cm². All other parts, the roof opening,
and the installed height match the 51.8 cm² reference at b2c5d9c.
The screen fabric is omitted from both CFD models.

Use `cases/still-intake.json` and `cases/still-outlet.json` for the matched
fan-only comparison. Both use zero ambient wind, a 1.6 mm lattice, and the
same actuator loss model with opposite 15 Pa drive settings.
