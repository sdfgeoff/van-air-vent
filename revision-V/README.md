# Revision V · intake with a single bonded mesh ring

The curb itself forms the lower half of the screen clamp. Its continuous ledge now reaches z14.25 mm, filling the 1.35 mm height previously occupied by a loose ring. The Ø140.9 mm woven disc fits in a Ø141.9 mm recess. One Ø141.3 mm retaining ring traps the outer 3.75 mm of mesh against the ledge. Bond the mesh and ring directly to the curb. Removing the lid leaves the screen on the curb; replacing worn mesh requires releasing that bond.

For an upgrade from the U intake, print the new curb. The U upper ring, lid, tip, fan mount and guard fit this version. Use U's ring only if it is available separately; a previously glued two-ring carrier cannot be dropped into the shallower ledge. The Ø100 mm roof opening and eight Ø5 mm holes on Ø125 PCD are shared with the outlet.

## Print and trial fit

Print one of each of the six files in print/ for a complete new intake. Millimetres; the STLs are bed-oriented. Print the ring flat, let it cool flat, and remove first-layer flare before dry fitting it. First try fit-sample/BondTrial-Curb.stl and BondTrial-UpperRing.stl with a scrap of the intended stainless cloth and your chosen PETG-compatible adhesive. Check the bond after full cure and after wetting. Verify that the ring beds evenly and the mesh stays flat. Use the actual material and printer settings for both trial and final parts.

## Assemble the exterior on the bench

1. **Curb.** Install eight M4 × 4 short inserts from below the curb, five beneath the lid, and four into the internal mount. The Ø5.7 mm pilots take the short insert design. Dry-fit the lid and curb with the four screws before bonding.
2. **Mesh and ring.** Use Screen-V.pdf at actual size. Cut one disc of 30-mesh 304 stainless (0.15 mm wire, 0.70 mm openings). Punch five plain Ø4.5 mm holes: one centre and four on Ø85 PCD. Lay the curb roof-face down. Dry-align the mesh using the four ear holes, apply adhesive to the annular ledge, lay the disc in the recess, and add the retaining ring with its flat face toward the mesh. Press adhesive through the weave within the overlap, weight the ring evenly and let it cure. Keep glue out of the visible mesh, bolt holes, roof bedding face and rain path.
3. **Lid.** Place the lid over the curb and support the assembly crown-down on a clean pad. Start four M4 × 16 countersunk screws upward through the ears and plain mesh holes into the lid. Tighten evenly, checking for trapped strands.
4. **Spike.** Pass the separate tip through the open throat from below. Use the fifth M4 × 16 to clamp the centre of the mesh between tip and lid. The curb, screen, retaining ring, lid and spike can now be handled as a single exterior unit.
5. **Roof and interior.** Confirm Fit-V.pdf against the printed curb and a scrap roof stack. Protect cut steel. Bed the entire curb flange and all eight roof penetrations; lower the completed exterior onto the roof. Align and clamp the internal mount from inside with eight M4 × 16 screws. Finally orient the padded 120 mm fan to blow into the van and fit the bare cabin guard with four M4 × 35 screws. No second screen is required.

For lid-only service with the roof clamp in place, support the tip, remove the centre screw and tip, and then release the four lid screws. Lift the lid from outside. The glued screen stays with the curb.

## Per-intake bill of materials

| Part | Quantity |
|---|---:|
| PETG curb, retaining ring (UpperRing), lid, spike (FairingTip), internal mount and cabin guard | 1 each |
| 30-mesh woven 304 stainless, Ø140.9 mm finished disc | 1 |
| Adhesive suitable for the chosen PETG and stainless cloth | 1 continuous annular bond |
| DIN 7991 M4 × 16, coarse stainless, Ø8 mm countersunk head | 13 |
| M4 × 35, same head | 4 |
| Short M4 × 4 brass heat-set inserts for Ø5.7 mm pilots | 17 |
| Noctua NF-A12x25 G2 PWM, 120 mm, supplied corner pads retained | 1 |
| Roof bedding, cut-edge protection, fused regulated 12 V wiring and fan control | Per installation |

The fit model assumes 1 mm roof sheet and 1.5 mm compressed bedding. Nominal lid diameter is 170.8 mm and installed height is 30 mm. The 20° rain sightline and 4.5 mm static clearance above 7 mm ridges are preserved. Build and verification logs document nominal screw, driver, fan and duct checks. These are geometric checks; delivered airflow, printed strength, adhesive durability and windblown-rain performance require physical testing.

Open Vent-V.FCStd or Vent-V.step for the installed printed parts. The pack includes roof and mesh templates, the section and assembly video. To regenerate, run build.py, verify.py, outputs.py and hardware_view.py with FreeCAD Python modules, then templates.py and movie.py. Supply the manufacturer's NF-A12x25 G2 STEP under ../reference/120mm/.
