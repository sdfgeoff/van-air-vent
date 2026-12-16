"""Summarize the matched 100 km/h, -15 Pa open-channel trials."""

import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from channel_results import outline
from results import load, metrics

root = Path("runs/open-study")
names = {
    "baseline": "Original open recess",
    "low-supported": "Lower lobe + bosses",
    "shallow": "Shallower recess",
    "rounded": "Rounded curb edge",
    "baffle": "Lid baffle",
}
fig, axes = plt.subplots(
    1, len(names), sharey=True, figsize=(13.5, 4), layout="constrained"
)
for (key, title), ax in zip(names.items(), axes, strict=True):
    folder = root / key
    for part, color in (
        ("Curb", "#217660"),
        ("Lid", "#344759"),
        ("UpperRing", "#996c35"),
    ):
        ax.add_collection(
            LineCollection(
                outline(folder / (part + ".stl"), 0.02), colors=color, linewidths=1.4
            )
        )
    ax.set(
        xlim=(64, 86), ylim=(0, 31), aspect="equal", xlabel="Radius (mm)", title=title
    )
    ax.grid(alpha=0.2)
axes[0].set_ylabel("Height above roof (mm)")
fig.savefig("results/Vent-open-profiles.png", dpi=165)
with Path("results/Vent-open-trials.csv").open("w") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(
        (
            "profile",
            "grid_mm",
            "insert_envelope",
            "sampled_min_cm2",
            "net_intake_m3h",
            "windward_pressure_Pa",
            "spray_launched",
            "near_seam",
            "upper_crest_hits",
            "through_roof",
            "unsettled",
        )
    )
    for key in [*names, "low", "baseline-fine", "low-supported-fine"]:
        folder = root / key
        area_text = (root / key.removesuffix("-fine") / "area.log").read_text()
        values = re.findall(r": ([\d.]+) cm2", area_text)
        if key != "low":
            assert "Crest to lid including baffle" in area_text
        grid, (x, y, z), mask, field = load(folder, "wind100")
        xx, yy = np.meshgrid(x, y)
        iz = np.argmin(abs(z - 3.9))
        # Fluid cells in the windward 90-degree sector immediately outside the flange.
        select = (
            (np.hypot(xx, yy) >= 74)
            & (np.hypot(xx, yy) <= 77)
            & (-yy >= abs(xx))
            & (mask[iz] == 0)
        )
        rows = list(csv.reader((folder / "spray.csv").open()))
        assert len(rows) == 4
        counts = np.array([r[2:] for r in rows], int).sum(axis=0)
        writer.writerow(
            (
                key,
                grid["dx"],
                "fail" if key == "low" else "pass",
                min(map(float, values)) if values else "",
                round(-metrics(folder, "wind100")["Qroof"], 2),
                round(float(np.mean(field[iz, :, :, 3][select])), 1),
                *counts,
            )
        )
