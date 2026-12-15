"""Compare the complete quarter-round crown against the two earlier lid profiles."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from scipy.ndimage import map_coordinates

from channel_results import outline
from lid_study import out, over_lid, runs, vertical
from results import load

designs = [
    ("Original chamfer", runs / "lid-original"),
    ("Rounded lower corner", runs / "lid-round"),
    ("Full quarter-round", runs / "lid-full"),
]


def profiles(comparison=designs, destination=out / "Vent-full-round-profiles.png"):
    fig, ax = plt.subplots(figsize=(7.3, 4.5), layout="constrained")
    legend = []
    for (name, folder), color in zip(
        comparison,
        ["#ab5834", "#007664"]
        if len(comparison) == 2
        else ["#ab5834", "#859aa2", "#007664"],
    ):
        ax.add_collection(
            LineCollection(outline(folder / "Lid.stl", 0), colors=color, linewidths=1.7)
        )
        legend.append(Line2D([], [], color=color, lw=2, label=name))
    ax.set(
        xlim=(-88, -66),
        ylim=(10, 32),
        aspect="equal",
        title="Lid crown profiles through the centre",
        xlabel="Along roof (mm)",
        ylabel="Height above roof (mm)",
    )
    ax.legend(handles=legend, loc="lower right", fontsize=8)
    fig.savefig(destination, dpi=175)
    plt.close(fig)


def reverse_fraction(folder, half=False):
    # Common flat patch on every lid, two millimetres above its top.
    g, (x, y, z), _, f = load(folder, "wind100", half=half)
    xx, yy = np.meshgrid(
        np.arange(-22 + 0.25, 22, 0.5), np.arange(-65 + 0.25, -15, 0.5)
    )
    coords = [
        np.full_like(xx, (32 - z[0]) / g["dx"]),
        (yy - y[0]) / g["dx"],
        (xx - x[0]) / g["dx"],
    ]
    uy = map_coordinates(f[:, :, :, 1], coords, order=1)
    return float((uy < 0).mean() * 100)


def horizontal_top(
    comparison=designs, destination=out / "Vent-full-round-horizontal.png"
):
    fig, axes = plt.subplots(
        1,
        len(comparison),
        figsize=(4.4 * len(comparison), 4.8),
        layout="constrained",
        sharey=True,
    )
    for ax, (name, folder) in zip(axes, comparison):
        _, (x, y, z), _, field = load(folder, "wind100")
        k = np.argmin(abs(z - 32))
        xi = np.flatnonzero(abs(x) <= 55)
        yi = np.flatnonzero((y >= -98) & (y <= 15))
        idx = np.ix_(yi, xi)
        u, v = (field[k, :, :, component][idx] for component in (0, 1))
        im = ax.pcolormesh(
            x[xi], y[yi], v, cmap="RdBu_r", vmin=-32, vmax=32, shading="nearest"
        )
        ax.streamplot(
            x[xi],
            y[yi],
            u,
            v,
            color="#27343e",
            linewidth=0.55,
            arrowsize=0.8,
            density=1.25,
        )
        ax.add_patch(
            plt.Rectangle((-22, -65), 44, 50, fill=False, lw=1.8, edgecolor="#eba118")
        )
        ax.set(aspect="equal", title=name, xlabel="Across roof (mm)")
    axes[0].set_ylabel("Along roof (mm) · wind enters from below")
    fig.colorbar(
        im, ax=axes, label="Along-wind velocity (m/s)", extend="both", shrink=0.8
    )
    fig.suptitle(
        "Horizontal cut 2 mm above the flat top  ·  100 km/h  ·  fan off", weight="bold"
    )
    fig.supxlabel(
        "Blue marks reverse flow. The orange box is the common patch used for comparison.",
        fontsize=10,
    )
    fig.savefig(destination, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    profiles()
    horizontal_top()
    vertical(designs, out / "Vent-full-round-vertical.png")
    for name, folder in designs:
        print(
            name,
            [
                (round(float(over_lid(path)), 2), round(reverse_fraction(path), 2))
                for path in (folder, folder.with_name(folder.name + "-coarse"))
            ],
        )
