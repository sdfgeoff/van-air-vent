"""Run the five baseline cases and save SI-valued (ux,uy,uz,p) averages."""

import json
import subprocess
import sys
from pathlib import Path

path = Path(sys.argv[1])
grid = json.loads((path / "grid.json").read_text())
# Align half-window with the solver's 32-step command batches.
steps = int(sys.argv[2]) if len(sys.argv) > 2 else 5119
start = steps - 1024
cases = [
    ("outlet", 0, 15),
    ("intake", 0, -15),
    ("wind20", 20 / 3.6, 0),
    ("wind50", 50 / 3.6, 0),
    ("wind100", 100 / 3.6, 0),
]
requested = [arg for arg in sys.argv[3:] if arg != "--surface"]
for name, wind, head in cases:
    if requested and name not in requested:
        continue
    cmd = [
        "target/release/vent-flow",
        path,
        *(grid[k] for k in ("nx", "ny", "nz", "dx")),
        grid["origin"][2],
        wind,
        head,
        steps,
        path / (name + ".bin"),
        start,
    ]
    if "--surface" in sys.argv:
        cmd.append("--surface")
    with (path / (name + ".log")).open("w") as log:
        subprocess.run(
            list(map(str, cmd)), stdout=log, stderr=subprocess.STDOUT, check=True
        )
