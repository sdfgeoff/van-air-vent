Open **Vent.FCStd** and edit this file in place. The current prototype has a rounded
176.8 mm lid and a drained outer crest integrated into the curb.

1. Under **Rounded lid → Rounded lid rim**, edit **Rounded crown profile (wider mouth)**.
2. Under **Curb with drained outer crest**, expand **DrainedLip** to find
   **Rounded outer crest → Outer crest profile** and **Eight radial drain gaps**.
   Four crossing slot tools cut the eight openings. The original recessed channel
   is under **Curb with recessed rain channel → Curb cutout**.
3. Sketch horizontal coordinates are radii and vertical coordinates are heights
   in millimetres. Close the sketch and recompute the document.

The existing interior mount, mesh retaining ring, fairing tip, fan guard and
hardware fit this assembly. The CFD geometry exporter reads these native solids
with the flags --smooth-channel and --full-round-lid. Git commit d17d806 contains
the preceding single-crest design.
