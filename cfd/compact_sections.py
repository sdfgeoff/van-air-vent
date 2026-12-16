"""Radial CAD comparison of the rounded-lid curb trials."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from channel_results import outline

fig, axes = plt.subplots(1, 3, figsize=(11, 4.1), sharey=True, layout="constrained")
for ax, (folder, name) in zip(
    axes,
    (
        ("lid-full", "Original cutout"),
        ("shoulder", "Solid sloping shoulder"),
        ("lip-coarse", "Splash lip with drains"),
    ),
):
    for part, colour in (
        ("Lid", "#46565e"),
        ("Curb", "#166759"),
        ("UpperRing", "#82603a"),
    ):
        ax.add_collection(
            LineCollection(
                outline(Path("runs", folder, part + ".stl"), 0.02),
                colors=colour,
                linewidths=1.8,
            )
        )
    ax.plot([63, 89], [0, 0], color="#69777d")
    ax.set(
        xlim=(63, 88), ylim=(-0.8, 29), aspect="equal", xlabel="Radius (mm)", title=name
    )
    ax.grid(alpha=0.16)
axes[0].set_ylabel("Height above roof (mm)")
fig.suptitle("Windward curb section  ·  common Ø170.8 mm lid", weight="bold")
fig.savefig("results/Vent-compact-trial-sections.png", dpi=165)
