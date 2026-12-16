Open **Vent.FCStd** to edit the current open-undercut prototype. The rounded lid
is 170.8 mm across. The lower rain channel, upper lip and mesh seat are all
drawn in one radial section.

1. Open **Curb — integral rain channel → CurbWithMounts → CurbRevolution → Curb
   section — bedding, lower channel and crest**. In the sketch, horizontal
   coordinates are radii and vertical coordinates are heights above the roof,
   in millimetres. The section revolves around the vertical centreline.
2. **MountingCore** retains the four lid attachments and eight insert lands.
   **InsertBores** cuts the eight roof-clamp insert pockets after the revolution.
3. Edit **Rounded lid rim profile** to change the lid. Close the sketch and
   recompute to update the assembly.

Commit 7812589 contains the drained two-crest prototype. Run the exporter from the root as described in the [project README](../README.md).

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
