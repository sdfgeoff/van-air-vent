"""Project representative 0.5 mm droplet paths against the two fine-grid CAD sections."""

import matplotlib.pyplot as plt
import numpy as np

from lid_study import cad_yz
from rain_screen import simulate
from weather_study import out, runs

fig, axes = plt.subplots(
    2, 2, figsize=(12, 4.8), layout="constrained", sharex=True, sharey=True
)
for col, (name, folder) in enumerate(
    (
        ("Previous flare", runs / "lid-flare"),
        ("External wind ring", runs / "guard-flare"),
    )
):
    for row, spray in enumerate((False, True)):
        ax = axes[row, col]
        paths = simulate(folder, spray, traces=True)
        y, z = np.arange(-132, -36, 0.16), np.arange(-1.5, 42, 0.16)
        solid = cad_yz(folder, paths[0][0, 0], y, z)
        solid |= (np.hypot(y[None, :], paths[0][0, 0]) >= 50) & (z[:, None] <= 1.5)
        ax.contourf(
            y, z, solid.astype(float), levels=[0.5, 1.5], colors=["#425558"], zorder=3
        )
        for path in paths:
            ax.plot(path[:, 1], path[:, 2], color="#147bb1", lw=0.9, alpha=0.85)
        ax.set(xlim=(-132, -37), ylim=(-1, 42), aspect="equal")
        if row == 0:
            ax.set_title(name, weight="bold")
        if row == 1:
            ax.set_xlabel("Downwind (mm)")
        if col == 0:
            ax.set_ylabel(
                ("Falling rain" if not spray else "Roof spray") + "\nHeight (mm)"
            )
fig.suptitle(
    "First-impact paths of 0.5 mm water drops in a 100 km/h headwind",
    fontsize=15,
    weight="bold",
)
fig.supxlabel(
    "Each row uses the same launch points and speeds for both lids. Paths stop at contact. Wind →",
    fontsize=10,
)
fig.savefig(out / "Vent-weather-rain-trails.png", dpi=165)
