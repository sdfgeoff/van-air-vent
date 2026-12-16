"""Compare the nominal compact CAD with a trial and show the drain layout."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Patch

from channel_results import outline
from horizontal_slice import solid_section

folder = Path("runs") / sys.argv[1]
base = Path("runs/lid-full")
fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.8), layout="constrained")
ax = axes[0]
for name, color in [("Lid", "#284c62"), ("Curb", "#157153"), ("UpperRing", "#835c38")]:
    for source, style, width, ink in (
        (folder, "-", 2, color),
        (base, "--", 0.9, "#8a8581"),
    ):
        ax.add_collection(
            LineCollection(
                outline(source / (name + ".stl"), 0.02),
                colors=ink,
                linewidths=width,
                linestyles=style,
            )
        )
ax.set(
    xlim=(63, 91),
    ylim=(0, 30.5),
    aspect="equal",
    xlabel="Radius (mm)",
    ylabel="Height above roof (mm)",
    title="Vertical section between drains",
)
ax.grid(alpha=0.2)
ax = axes[1]
# At z=7 the centre-plane geometry shows the open drainage breaks.
coords = np.arange(-80, 80.01, 0.35)
solid = solid_section(folder, coords, coords, 7.0)
ax.contourf(coords, coords, solid.astype(float), levels=[0.5, 1.5], colors=["#157153"])
ax.set(
    xlim=(-80, 80),
    ylim=(-80, 80),
    aspect="equal",
    xlabel="Across roof (mm)",
    ylabel="Along roof (mm)",
    title="Horizontal section at 7 mm",
)
fig.legend(
    handles=[
        Patch(color="#157153", label="Trial curb / installed solids in plan"),
        Patch(color="#284c62", label="Trial lid"),
        plt.Line2D([], [], c="#8a8581", ls="--", label="Original profile"),
    ],
    loc="outside lower center",
    ncol=3,
)
fig.savefig("results/Vent-compact-" + sys.argv[1] + "-detail.png", dpi=165)
