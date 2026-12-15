"""Compare flux and windward pressure on full-resolution mean fields."""

import csv
import sys
from pathlib import Path

import numpy as np

from results import CASES, load, metrics, plt, section


def windward_patch(directory, case):
    _grid, (x, y, z), mask, field = load(directory, case)
    radius = np.hypot(x[None, :], y[:, None])
    # Same physical patch in both shapes, immediately upstream of the crest.
    arc = (radius >= 74) & (radius <= 79) & (y[:, None] < -0.9 * radius)
    layer = (z >= 9) & (z <= 15)
    values = field[layer][arc[None, :, :] & (mask[layer] != 1)]
    return float(values[:, 3].mean()), float(values[:, 2].mean())


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "grid",
            "case",
            "net_roof_m3h",
            "net_fan_m3h",
            "outward_roof_m3h",
            "inward_roof_m3h",
            "half_window_net_change_m3h",
            "windward_patch_Pa",
            "windward_patch_vertical_ms",
        ]
    )
    for variant in ("fine", "base", "undercut"):
        directory = Path("runs") / variant
        cases = ("outlet", "wind100") if variant == "undercut" else CASES
        for case in cases:
            values = metrics(directory, case)
            first = metrics(directory, case, True)
            difference = 2 * (values["Qroof"] - first["Qroof"])
            fields = [values[key] for key in ("Qroof", "Qfan", "Qup", "Qdown")]
            writer.writerow(
                [
                    variant,
                    case,
                    *[
                        round(v, 3)
                        for v in [*fields, difference, *windward_patch(directory, case)]
                    ],
                ]
            )


def comparison_plot(out):
    fig, axes = plt.subplots(2, 2, figsize=(12, 5.8), layout="constrained")
    for row, case in enumerate(("outlet", "wind100")):
        for col, (directory, label) in enumerate(
            (("fine", "Revision W"), ("undercut", "Recessed outer curb"))
        ):
            ax = axes[row, col]
            section(ax, fig, case, Path("runs") / directory, detail=True)
            ax.set(xlim=(-90, -57), ylim=(1, 27))
            ax.set_title(f"{label}  /  {CASES[case]}", loc="left", fontsize=10)
    fig.suptitle(
        "Effect of recessing the outer curb  /  same grid, cut and pressure scales",
        weight="bold",
        size=14,
    )
    fig.savefig(out, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
    comparison_plot(Path("results/Vent-W-undercut.png"))
