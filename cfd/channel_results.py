"""Compare the two CAD sections, their wall links and horizontal wind fields."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from scipy.ndimage import map_coordinates
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter
from vtkmodules.vtkIOGeometry import vtkSTLReader

from results import ROOT, load, metrics, sample_field

runs = Path("runs")
output = Path("results")
designs = [("Revision W", "w-surface"), ("Lower channel", "channel-surface")]


def outline(path, x):
    reader = vtkSTLReader()
    reader.SetFileName(str(path))
    plane = vtkPlane()
    plane.SetNormal(1, 0, 0)
    plane.SetOrigin(x, 0, 0)
    cut = vtkCutter()
    cut.SetInputConnection(reader.GetOutputPort())
    cut.SetCutFunction(plane)
    cut.Update()
    poly = cut.GetOutput()
    segments = []
    for i in range(poly.GetNumberOfCells()):
        cell = poly.GetCell(i)
        pts = [
            poly.GetPoint(cell.GetPointId(j))[1:]
            for j in range(cell.GetNumberOfPoints())
        ]
        segments.append(pts)
    return segments


def wall_sections():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained", sharey=True)
    for ax, (title, path) in zip(axes, designs):
        folder = runs / path
        g = json.loads((folder / "grid.json").read_text())
        dx = g["dx"]
        ox, oy, oz = g["origin"]
        j = 110
        links = np.memmap(
            folder / "wall-links.bin",
            dtype="u1",
            mode="r",
            shape=(g["nz"], g["ny"], g["nx"], 20),
        )
        for solid in ("Curb", "Lid"):
            ax.add_collection(
                LineCollection(
                    outline(folder / (solid + ".stl"), ox + j * dx),
                    colors="#193e48",
                    linewidths=2,
                )
            )
        for k, (vy, vz) in {
            2: (1, 0),
            3: (-1, 0),
            4: (0, 1),
            5: (0, -1),
            14: (1, 1),
            15: (-1, -1),
            16: (1, -1),
            17: (-1, 1),
        }.items():
            z, y = np.nonzero(links[:, :, j, k])
            frac = (links[z, y, j, k].astype(float) - 1) / 252
            ax.scatter(
                oy + (y - vy * frac) * dx,
                oz + (z - vz * frac) * dx,
                s=4,
                color="#c35a23",
                zorder=4,
            )
        ax.axhline(11.5, ls="--", lw=0.9, color="#4b85ad", label="Lid bottom · 11.5 mm")
        ax.set(
            xlim=(-86, -58),
            ylim=(2, 24),
            aspect="equal",
            title=title,
            xlabel="Along roof (mm)",
        )
        ax.legend(loc="upper right", fontsize=8)
    axes[0].set_ylabel("Height above roof (mm)")
    fig.suptitle("CAD section and intersections used by the solver", weight="bold")
    fig.savefig(output / "Vent-W-curved-walls.png", dpi=170)
    plt.close(fig)


def side_flow(folder, half=False):
    # Tangential discharge across two radial sections +/-45 degrees from upstream.
    # Fixed physical integration windows for both designs and grids; fluid-solid
    # interpolation includes zero solid velocity.
    g, (x, y, z), _mask, f = load(folder, "wind100", half=half)
    delta = 0.25
    r, h = np.meshgrid(
        np.arange(66 + delta / 2, 84, delta), np.arange(5 + delta / 2, 12, delta)
    )
    total = 0.0
    for angle, sign in [(-np.pi / 4, 1), (-3 * np.pi / 4, -1)]:
        coords = [
            (h - z[0]) / g["dx"],
            (r * np.sin(angle) - y[0]) / g["dx"],
            (r * np.cos(angle) - x[0]) / g["dx"],
        ]
        ux, uy = [map_coordinates(f[:, :, :, k], coords, order=1) for k in (0, 1)]
        total += (
            np.sum(sign * (-ux * np.sin(angle) + uy * np.cos(angle)))
            * delta**2
            * 0.0036
        )
    return total


def wind_sections():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5), layout="constrained", sharey=True)
    for ax, (title, path) in zip(axes, designs):
        _g, (x, y, z), m, f = load(runs / path, "wind100")
        k = np.argmin(abs(z - 9.6))
        u, v = [np.ma.masked_array(f[k, :, :, i], mask=m[k] == 1) for i in (0, 1)]
        speed = np.hypot(u, v)
        cmap = plt.colormaps["viridis"].copy()
        cmap.set_bad("#384047")
        im = ax.pcolormesh(x, y, speed, cmap=cmap, vmin=0, vmax=36, shading="nearest")
        ax.streamplot(
            x, y, u, v, color="white", density=3, linewidth=0.55, arrowsize=0.75
        )
        for theta in (-np.pi / 4, -3 * np.pi / 4):
            ax.plot(
                np.array([66, 84]) * np.cos(theta),
                np.array([66, 84]) * np.sin(theta),
                color="orange",
                lw=3,
            )
        ax.set(
            xlim=(-95, 95),
            ylim=(-100, 25),
            aspect="equal",
            title=title,
            xlabel="Across roof (mm)",
        )
    axes[0].set_ylabel("Along roof (mm) · wind enters from below")
    fig.colorbar(im, ax=axes, label="Horizontal mean air speed (m/s)", shrink=0.65)
    fig.suptitle("100 km/h · fan off · horizontal section at 9.6 mm", weight="bold")
    fig.savefig(output / "Vent-W-channel-wind.png", dpi=160)
    plt.close(fig)


def vertical_sections():
    fig, axes = plt.subplots(2, 2, figsize=(12, 6.8), layout="constrained")
    cmap = plt.colormaps["RdBu_r"].copy()
    cmap.set_bad("#3d454c")
    for col, (title, path) in enumerate(designs):
        folder = runs / path
        _, (x, y, z), mask, field = load(folder, "wind100")
        j = np.argmin(abs(x - 16.8))
        walls = [outline(folder / (part + ".stl"), x[j]) for part in ("Curb", "Lid")]
        for row, (left, right, bottom, top) in enumerate(
            [(-115, 135, -44, 64), (-91, -50, 0, 26)]
        ):
            ax = axes[row, col]
            yi = np.flatnonzero((y >= left - 2) & (y <= right + 2))
            zi = np.flatnonzero((z >= bottom - 2) & (z <= top + 2))
            selected = np.ix_(zi, yi)
            solid = mask[:, :, j][selected] == 1
            uy, uz, pressure = [
                np.ma.array(field[:, :, j, k][selected], mask=solid) for k in (1, 2, 3)
            ]
            im = ax.pcolormesh(
                y[yi],
                z[zi],
                pressure,
                cmap=cmap,
                vmin=-465,
                vmax=465,
                shading="nearest",
            )
            ax.streamplot(
                y[yi],
                z[zi],
                uy,
                uz,
                color="#1e2933",
                density=1.35,
                linewidth=0.6,
                arrowsize=0.75,
            )
            for segments in walls:
                ax.add_collection(
                    LineCollection(segments, colors="#10171b", linewidths=0.8)
                )
            ax.set(
                xlim=(left, right),
                ylim=(bottom, top),
                aspect="equal",
                xlabel="Along roof (mm)",
            )
            if col == 0:
                ax.set_ylabel("Height above roof (mm)")
            if row == 0:
                ax.set_title(title, weight="bold")
                ax.add_patch(
                    plt.Rectangle(
                        (-91, 0), 41, 26, fill=False, edgecolor="#f7aa21", linewidth=1.4
                    )
                )
    fig.colorbar(
        im, ax=axes, label="Mean gauge pressure (Pa)", shrink=0.83, extend="both"
    )
    fig.suptitle(
        "Vertical section through the roof vent  ·  100 km/h wind →  ·  fan off",
        weight="bold",
    )
    fig.supxlabel(
        "Lower panels enlarge the outlined windward lip. Arrows follow mean velocity in the cut at X = 16.8 mm.",
        fontsize=10,
    )
    fig.savefig(output / "Vent-W-vertical-wind.png", dpi=170)
    plt.close(fig)


def viewer():
    fields = {}
    for title, path in designs:
        field = sample_field(runs / path, "wind100")
        field["name"] = title + " · 100 km/h"
        fields[path] = field
    template = (ROOT / "viewer.html").read_text()
    html = (
        template.replace("Revision W", "Curb comparison")
        .replace('<option value="xy">', '<option value="xy" selected>')
        .replace('v === "xy" ? 12 : 16', 'v === "xy" ? 9.6 : 16')
        .replace("Fan runs use a nominal 15 Pa head.", "Both runs have the fan off.")
        .replace("/*FIELD_DATA*/ {}", json.dumps(fields, separators=(",", ":")))
    )
    with ZipFile(
        output / "Vent-W-channel-viewer.zip", "w", compression=ZIP_DEFLATED
    ) as archive:
        archive.writestr("Vent-W-channel.html", html)


if __name__ == "__main__":
    wall_sections()
    wind_sections()
    vertical_sections()
    viewer()
    for path in ("w-coarse", "channel-coarse", "w-surface", "channel-surface"):
        print(
            path,
            "side windows / net roof (m³/h)",
            round(side_flow(runs / path), 2),
            round(metrics(runs / path, "wind100")["Qroof"], 2),
        )
