"""Collect flow, spray and CAD measurements for the two directly sketched curbs."""

import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from channel_results import outline
from results import metrics

root = Path("runs/open-study")
fig, ax = plt.subplots(figsize=(7, 5), layout="constrained")
for name, label, color in [
    ("native-1.5", "Lip extended 1.5 mm", "#318b79"),
    ("native-0", "Original lip radius", "#4b568d"),
]:
    line = LineCollection(
        outline(root / name / "Curb.stl", 0.02),
        colors=color,
        linewidths=1.6,
        label=label,
    )
    ax.add_collection(line)
ax.axvline(73, linestyle=":", color="0.4", label="Bedding edge")
ax.set(
    xlim=(64, 76),
    ylim=(0, 17),
    aspect="equal",
    xlabel="Radius (mm)",
    ylabel="Height above roof (mm)",
)
ax.legend(fontsize=8)
ax.grid(alpha=0.15)
fig.savefig("results/Vent-native-profiles.png", dpi=180)
with Path("results/Vent-native-trials.csv").open("w") as fp:
    w = csv.writer(fp, lineterminator="\n")
    w.writerow(
        (
            "extension_mm",
            "grid_mm",
            "minimum_sampled_area_cm2",
            "net_intake_m3h",
            "spray_launched",
            "near_seam",
            "crest_hits_R65_to_75",
            "through_roof",
            "unsettled",
        )
    )
    for v in ("0", "1.5"):
        base = root / ("native-" + v)
        area = (base / "verified-area.log").read_text()
        assert "Extended crest to rounded lid" in area
        for suffix, dx in (("", 2.5), ("-fine", 1.6)):
            d = base.with_name(base.name + suffix)
            rows = list(csv.reader((d / "full-crest.csv").open()))
            assert len(rows) == 4
            w.writerow(
                (
                    v,
                    dx,
                    min(map(float, re.findall(r": ([\d.]+) cm2", area))),
                    round(-metrics(d, "wind100")["Qroof"], 2),
                    *np.array([row[2:] for row in rows], int).sum(axis=0),
                )
            )
