"""Summarize finished flow and particle cases, keeping missing runs out of the table."""

import csv
from pathlib import Path

from results import metrics

runs = Path("runs")
out = Path("results")
cases = {
    "lid-full": ("Compact full-round lid with curb cutout", 0),
    "lid-flare": ("Previous flare", 0),
    "ref-yaw": ("Previous flare", 90),
    "lid-flare-quarter": ("Previous flare", 45),
    "shield6": ("183 mm low rim", 0),
    "shield12": ("195 mm low rim", 0),
    "baffle": ("219 mm canopy and drip", 0),
    "canopy": ("219 mm canopy", 0),
    "swept-short": ("180 mm shallow crown", 0),
    "swept": ("198 mm shallow crown", 0),
    "side": ("Side opening", 0),
    "side-yaw": ("Side opening", 90),
    "wind-ring": ("Wind ring, narrow outlet", 0),
    "guard-flare": ("Guarded flare", 0),
    "guard-flare-quarter": ("Guarded flare", 45),
    "guard-flare-yaw": ("Guarded flare", 90),
    "stock-flare": ("Previous flare on stock W curb", 0),
}

with (out / "Vent-weather-flow.csv").open("w") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        [
            "design",
            "angle_deg",
            "case",
            "grid_mm",
            "inward_m3h",
            "outward_m3h",
            "net_outward_m3h",
            "first_half_inward_m3h",
        ]
    )
    for variant, (label, angle) in cases.items():
        for suffix, dx in (("-coarse", 2.5), ("", 1.6)):
            folder = runs / (variant + suffix)
            for case in ("wind100", "wind50", "wind20", "intake", "outlet"):
                if (folder / (case + ".bin")).exists():
                    m = metrics(folder, case)
                    writer.writerow(
                        [
                            label,
                            angle,
                            case,
                            dx,
                            *[round(m[k], 3) for k in ("Qdown", "Qup", "Qroof")],
                            round(metrics(folder, case, True)["Qdown"], 3),
                        ]
                    )
with (out / "Vent-weather-droplets.csv").open("w") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        [
            "design",
            "angle_deg",
            "launch",
            "diameter_mm",
            "released",
            "near_outer_curb",
            "over_inner_crest",
            "through_roof",
            "still_in_domain_at_60ms",
        ]
    )
    for variant, (label, angle) in cases.items():
        data = runs / variant / "rain.csv"
        if data.exists():
            for row in csv.reader(data.read_text().splitlines()):
                assert row[0] == variant and len(row) == 8
                writer.writerow([label, angle, *row[1:]])
