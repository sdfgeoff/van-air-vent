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

Commit 7812589 contains the drained two-crest prototype. For the CFD exporter
use --smooth-channel --full-round-lid to select the finished CAD solids.
