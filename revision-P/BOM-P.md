# Revision P camper roof vent — bill of materials

Build quantity: one bed intake and two kitchen exhausts. All three use the same hardware. Reverse the fan for the exhausts. Counts below are installed quantities.

## 1. Printed and purchased parts

| Item | Specification | One vent | Three vents |
|---|---|---:|---:|
| Lid | PETG, print/Lid.stl | 1 | 3 |
| Curb | PETG, print/Curb.stl | 1 | 3 |
| Internal fan mount | PETG, print/InternalMount.stl | 1 | 3 |
| Lower fairing tip | PETG, print/FairingTip.stl | 1 | 3 |
| Fan | Noctua NF-A14x25 G2 PWM, square 140 mm, 12 V, 4-pin, 124.5 mm mounting pitch. Retain the supplied corner pads for the 27 mm stack. | 1 | 3 |
| Finger guard | 140 mm wire grille on exposed cabin face, 124.5 mm square mounting pitch, holes accepting M4 screws | 1 | 3 |
| Mosquito screen | Ø138 mm fine mesh disc, nominal 0.25 mm compressed thickness. Eight Ø8.9 mm holes on Ø125 PCD and one Ø4.5 mm centre hole. Use Screen-P.pdf. | 1 | 3 |

A 300 × 300 mm mesh sheet yields four discs. The optional fit-sample prints are extra.

## 2. Hardware

| Item | Joint | One vent | Three vents |
|---|---|---:|---:|
| M4 × 4 mm short brass heat-set insert, Ø5.7 mm installation hole | 16 in curb, 4 in internal mount, 1 in lid centre | 21 | 63 |
| M4 × 16 mm stainless 90° countersunk, DIN 7991, nominal Ø8 mm head | Interior roof clamp to curb | 8 | 24 |
| M4 × 16 mm stainless socket cap, Ø7 × 4 mm head | 8 lid to curb and 1 fairing tip to lid | 9 | 27 |
| M4 × 35 mm stainless socket cap | Fan and wire guard to internal mount | 4 | 12 |
| M4 flat washers or tubular spacers | One stack per fan screw. Choose thickness so guard lug + stack = 4 mm. For a 2 mm lug, use a 2 mm spacer. | 4 positions | 12 positions |

All screws use M4 × 0.7 coarse thread. Order 63 inserts plus spares for three vents. Use the short 4 mm long insert specified for a Ø5.7 mm pilot. [CNC Kitchen M4 short insert](https://cnckitchen.store/products/heat-set-insert-m4-x-4-short-version-100-pieces)

Countersunk screw length includes the head. Socket-cap length is measured under the head. The countersunk roof screws sit flush under the internal mount to clear the fan. Check the head diameter against the drawing before ordering. The roof stack assumes 1 mm roof sheet and 1.5 mm compressed bedding. Trial-fit on matching scrap before drilling the vehicle.

## 3. Sealing, power and control

| Item | Quantity for all three | Selection or use |
|---|---|---|
| Roof bedding | 3 continuous flange beds | Roof-compatible non-hardening bedding, e.g. suitable butyl tape, around the opening and all eight penetrations per vent. Target 1.5 mm compressed. |
| Screen-edge seal | 3 thin continuous beads | Removable sealant compatible with the PETG and mesh; allow about 1.1 m of bead total plus waste. Keep the drains clear. |
| Cut-edge coating | As needed for 3 openings and 24 holes | Primer/touch-up compatible with the vehicle roof finish for exposed cut steel. |
| Regulated 12 V DC supply | 1 shared feed | Existing suitable supply or a vehicle-compatible 12 V regulator sized for the battery voltage range. The three specified fans total 0.57 A / 6.84 W maximum before controller losses. A 1 A or greater regulated output gives margin for the fans. |
| Feed fuse and holder | 1 shared protected circuit | Use an existing suitably fused branch or provide a holder and fuse selected for the installed wiring and regulator. |
| 4-pin PC-fan PWM speed control | 2 independent channels | One for the intake, one for the two kitchen fans. Choose controls providing the fan's PWM logic signal with continuous 12 V power. |
| Two-way 4-pin PWM fan splitter | 1 if kitchen controller has one output | Select one that passes only one tach signal back. A controller with two fan outputs can replace it. |
| Fan connectors, harness and extensions | 3 disconnectable fan drops; cable to measured length | Use the supplied fan plugs as service disconnects. Allow for the roughly 2 m separation and actual cable routing. Include any mating leads, crimps, heat-shrink, clips and chafe protection required by the route. |

The regulator, fuse rating, wiring lengths and exact PWM controller are installation choices. The housing CAD checks the fan and mounting hardware. [Fan dimensions, current, voltage limits and included extension](https://www.noctua.at/en/products/nf-a14x25-g2-pwm/specifications)

## 4. Build references

Use the revision P pack: Vent-P.FCStd / Vent-P.step, print/, Fit-P.pdf and Screen-P.pdf. Roof opening Ø100 mm, eight Ø5 clearance holes on Ø125 PCD. The lid is Ø180 mm and 29 mm high above the flat skin at the modelled bedding thickness. For a first trial, allow scrap sheet, spare inserts and filament for the two fit-sample pieces. Installation tools are reusable and excluded from the installed counts.
