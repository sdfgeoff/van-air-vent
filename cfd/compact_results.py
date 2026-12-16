"""Summarize completed compact-vent flow runs and the same droplet launch sets."""

import csv
from pathlib import Path

from results import metrics

root = Path("runs")
out = Path("results")
names = ("lid-full", "shoulder", "lip", "inset", "high", "twin")
with (out / "Vent-compact-wind.csv").open("w") as file:
    table = csv.writer(file, lineterminator="\n")
    table.writerow(
        (
            "profile",
            "heading_deg",
            "spacing_mm",
            "case",
            "inward_m3h",
            "net_outward_m3h",
        )
    )
    for name in names:
        for wind_angle, tag in ((0, ""), (45, "-quartering"), (90, "-crosswind")):
            for dx, suffix in ((2.5, "-coarse"), (1.6, "")):
                folder = root / (name + tag + suffix)
                for case in ("wind100", "wind50", "wind20", "intake", "outlet"):
                    if (folder / (case + ".bin")).is_file():
                        m = metrics(folder, case)
                        table.writerow(
                            (
                                name,
                                wind_angle,
                                dx,
                                case,
                                round(m["Qdown"], 3),
                                round(m["Qroof"], 3),
                            )
                        )
with (out / "Vent-compact-water.csv").open("w") as file:
    table = csv.writer(file, lineterminator="\n")
    table.writerow(
        (
            "profile",
            "heading_deg",
            "launch",
            "diameter_mm",
            "launched",
            "near_outer_curb",
            "inside_69mm_radius",
            "upper_crest_impacts",
            "over_inner_crest",
            "through_roof",
            "unsettled_at_60ms",
        )
    )
    for name in names:
        for angle, tag in ((0, ""), (45, "-quartering"), (90, "-crosswind")):
            folder = root / (name + tag)
            files = [folder / (s + ".csv") for s in ("rain", "recess", "crest")]
            if not all(f.exists() for f in files):
                continue
            tables = [list(csv.reader(f.read_text().splitlines())) for f in files]
            assert all(len(t) == 8 for t in tables), files
            for a, b, c in zip(*tables, strict=True):
                assert a[:4] == b[:4] == c[:4]
                table.writerow((name, angle, *a[1:5], b[4], c[4], *a[5:]))

with (out / "Vent-compact-crest.csv").open("w") as file:
    table = csv.writer(file, lineterminator="\n")
    table.writerow(
        (
            "profile",
            "heading_deg",
            "spacing_mm",
            "launch",
            "released",
            "direct_upper_crest_hits",
        )
    )
    for name in names:
        for angle, tag in ((0, ""), (45, "-quartering"), (90, "-crosswind")):
            for dx, suffix in ((2.5, "-coarse"), (1.6, "")):
                src = (root / (name + tag + suffix)) / "crest.csv"
                if not src.is_file():
                    continue
                rows = list(csv.reader(src.read_text().splitlines()))
                assert len(rows) == 8, src
                for case in ("rain", "spray"):
                    batch = [r for r in rows if r[1] == case]
                    table.writerow(
                        (
                            name,
                            angle,
                            dx,
                            case,
                            sum(int(r[3]) for r in batch),
                            sum(int(r[4]) for r in batch),
                        )
                    )
