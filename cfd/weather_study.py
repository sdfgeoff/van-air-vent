"""Create the CAD profile sheet and paired CFD sections for the rain-guard study."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle

from channel_results import outline
from horizontal_slice import solid_section
from lid_study import cad_yz
from results import load

runs, out = Path("runs"), Path("results")


def profiles():
    fig, axes = plt.subplots(
        3, 1, figsize=(9.5, 6.2), sharex=True, layout="constrained"
    )
    for ax, (directory, label) in zip(
        axes,
        (
            ("lid-flare", "A   Previous flare"),
            ("baffle-coarse", "B   Wider canopy with an internal drip"),
            ("guard-flare-coarse", "C   Previous flare with an external wind ring"),
        ),
    ):
        for name, color in (
            ("Lid", "#a34319"),
            ("Curb", "#2c5462"),
            ("UpperRing", "#2c5462"),
            ("FairingTip", "#2c5462"),
        ):
            ax.add_collection(
                LineCollection(
                    outline(runs / directory / (name + ".stl"), 0.02),
                    colors=color,
                    linewidths=1.4,
                )
            )
        ax.add_patch(Rectangle((-120, -2), 70, 2, color="#879798"))
        ax.add_patch(Rectangle((50, -2), 70, 2, color="#879798"))
        ax.set(
            xlim=(-118, 118),
            ylim=(-2, 36),
            aspect="equal",
            yticks=[0, 15, 30],
            ylabel="Height (mm)",
        )
        ax.set_title(label, loc="left", fontsize=11, weight="bold")
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=0.15)
    axes[-1].set_xlabel("Distance along roof through vent centre (mm)")
    fig.suptitle("Where to deflect the wind?", weight="bold", fontsize=16)
    fig.savefig(out / "Vent-weather-profiles.png", dpi=165)
    plt.close(fig)


def flow_sections(cases, destination, heading, fan="fan off"):
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(12, 8.5),
        layout="constrained",
        gridspec_kw={"height_ratios": [1, 1.8]},
    )
    for col, (name, folder) in enumerate(cases):
        g, (x, y, z), mask, f = load(folder, "wind100")
        j, k = np.argmin(abs(x - 16.8)), np.argmin(abs(z - 13.0))
        ax = axes[0, col]
        fluid = mask[:, :, j] != 1
        field = [np.ma.array(f[:, :, j, c], mask=~fluid) for c in (1, 2, 3)]
        ax.pcolormesh(
            y, z, field[2], cmap="RdBu_r", vmin=-465, vmax=465, rasterized=True
        )
        ax.streamplot(
            y,
            z,
            *field[:2],
            density=(2.5, 1.5),
            linewidth=0.5,
            color="#283942",
            arrowsize=0.65,
        )
        yy, zz = np.arange(-125, 125.1, 0.35), np.arange(-8, 55.1, 0.35)
        solids = cad_yz(folder, x[j], yy, zz)
        Y, Z = np.meshgrid(yy, zz)
        solids |= (np.hypot(Y, x[j]) >= 50) & (Z <= 1.5) & (Z >= -1.0)
        across = abs(Y) if heading == "Crosswind" else abs(x[j])
        solids |= (across >= 77.5) & (across <= 102.5) & (Z >= 0) & (Z <= 7)
        ax.contourf(
            yy,
            zz,
            solids.astype(float),
            levels=[0.5, 1.5],
            colors=["#293a40"],
            zorder=5,
        )
        ax.set(
            xlim=(-125, 125),
            ylim=(-8, 55),
            title=name,
            aspect="equal",
            xlabel="Downwind (mm)",
        )
        if col == 0:
            ax.set_ylabel("Height above roof (mm)")
        ax = axes[1, col]
        fluid = mask[k] != 1
        u, v = [np.ma.array(f[k, :, :, c], mask=~fluid) for c in (0, 1)]
        ax.pcolormesh(
            x, y, np.hypot(u, v), cmap="viridis", vmin=0, vmax=38, rasterized=True
        )
        ax.streamplot(
            x, y, u, v, color="white", density=2, linewidth=0.5, arrowsize=0.65
        )
        xy = np.arange(-124, 124.1, 0.35)
        solid = solid_section(folder, xy, xy, z[k])
        ax.contourf(
            xy, xy, solid.astype(float), levels=[0.5, 1.5], colors=["#293a40"], zorder=5
        )
        ax.set(
            xlim=(-123, 123),
            ylim=(-123, 123),
            aspect="equal",
            xlabel="Across wind (mm)",
        )
        if col == 0:
            ax.set_ylabel("Downwind (mm)")
    for row, cmap, units, lo, hi in (
        (0, "RdBu_r", "Mean gauge pressure (Pa)", -465, 465),
        (1, "viridis", "Horizontal speed (m/s)", 0, 38),
    ):
        from matplotlib.cm import ScalarMappable
        from matplotlib.colors import Normalize

        fig.colorbar(
            ScalarMappable(norm=Normalize(lo, hi), cmap=cmap),
            ax=axes[row, :],
            shrink=0.78,
            label=units,
            extend="both",
        )
    fig.suptitle(f"{heading} at 100 km/h  ·  {fan}", fontsize=16, weight="bold")
    fig.supxlabel(
        f"Vertical cut at x = {x[j]:.1f} mm (wind →)    •    Horizontal cut at z = {z[k]:.1f} mm (wind ↑)    •    {g['dx']} mm flow grid"
    )
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    import sys

    profiles()
    if "--sections" in sys.argv:
        suffix = "-coarse" if "--coarse" in sys.argv else ""
        for heading, base, guard in (
            ("Headwind", "lid-flare", "guard-flare"),
            ("Crosswind", "ref-yaw", "guard-flare-yaw"),
        ):
            cases = [
                ("Previous flare", runs / (base + suffix)),
                ("Flare with outer wind ring", runs / (guard + suffix)),
            ]
            flow_sections(
                cases, out / f"Vent-weather-{heading.lower()}{suffix}.png", heading
            )
