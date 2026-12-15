"""Compare the outer lid bend with thin walls active in both simulations."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from scipy.ndimage import map_coordinates
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkImagingStencil import (
    vtkImageStencilToImage,
    vtkPolyDataToImageStencil,
)
from vtkmodules.vtkIOGeometry import vtkSTLReader

from case_parts import installed_stls
from channel_results import outline
from horizontal_slice import horizontal
from results import load
from wall_links import DIRECTIONS

runs = Path("runs")
out = Path("results")
cases = [("Original lid", runs / "lid-original"), ("Rounded lid", runs / "lid-round")]


def lip_check():
    folder = cases[0][1]
    grid = json.loads((folder / "grid.json").read_text())
    shape = tuple(grid[k] for k in ("nz", "ny", "nx"))

    def links(d):
        return np.memmap(d / "wall-links.bin", dtype="u1", mode="r", shape=(*shape, 20))

    now = links(folder)
    mask = np.fromfile(folder / "mask.bin", dtype="u1").reshape(shape)
    oldcount = newcount = 0
    selected = []
    for pair, d in enumerate(DIRECTIONS):
        for rev in (0, 1):
            slot = pair * 2 + rev
            v = np.array(d) * (1 - 2 * rev)
            inds = np.argwhere(now[..., slot] > 0)
            zz, yy, xx = inds.T
            frac = (now[zz, yy, xx, slot].astype(float) - 1) / 252
            pts = grid["origin"] + grid["dx"] * (inds[:, ::-1] - frac[:, None] * v)
            x, y, z = pts.T
            region = (
                (np.hypot(x, y) > 70.95)
                & (np.hypot(x, y) < 72.4)
                & (z > 14.55)
                & (z <= 15.88)
            )
            seen = mask[zz - v[2], yy - v[1], xx - v[0]] == 1
            newcount += region.sum()
            oldcount += (seen & region).sum()
            cut = (
                (xx == 110)
                & (v[0] == 0)
                & (y > -72)
                & (y < -66)
                & (z > 12.7)
                & (z < 17)
            )
            selected.extend(zip(y[cut], z[cut], seen[cut]))
    fig, ax = plt.subplots(figsize=(7, 3.8), layout="constrained")
    ax.add_collection(
        LineCollection(
            outline(folder / "Curb.stl", 16.8), colors="#203740", linewidths=1.5
        )
    )
    a = np.array(selected)
    for seen, name, color in [
        (True, "Previously detected", "#477bb0"),
        (False, "Added wall crossings", "#c65d19"),
    ]:
        subset = a[a[:, 2] == seen]
        ax.scatter(subset[:, 0], subset[:, 1], s=35, label=name, color=color, zorder=4)
    ax.set(
        xlim=(-72, -66),
        ylim=(12.7, 17),
        aspect="equal",
        xlabel="Along roof (mm)",
        ylabel="Height (mm)",
        title="Curb crest at X = 16.8 mm",
    )
    ax.legend(loc="upper right", fontsize=8)
    fig.savefig(out / "Vent-crest-link-audit.png", dpi=180)
    plt.close(fig)
    print("Directed wall crossings within upper outer crest", oldcount, newcount)


def cad_yz(folder, x, y, z):
    solid = np.zeros((len(z), len(y)), dtype=bool)
    for path in installed_stls(folder):
        r = vtkSTLReader()
        r.SetFileName(str(path))
        st = vtkPolyDataToImageStencil()
        st.SetInputConnection(r.GetOutputPort())
        st.SetOutputOrigin(x, y[0], z[0])
        st.SetOutputSpacing(1, y[1] - y[0], z[1] - z[0])
        st.SetOutputWholeExtent(0, 0, 0, len(y) - 1, 0, len(z) - 1)
        im = vtkImageStencilToImage()
        im.SetInputConnection(st.GetOutputPort())
        im.SetInsideValue(1)
        im.SetOutsideValue(0)
        im.SetOutputScalarTypeToUnsignedChar()
        im.Update()
        solid |= (
            vtk_to_numpy(im.GetOutput().GetPointData().GetScalars()).reshape(
                solid.shape
            )
            > 0
        )
    return solid


def vertical(designs, destination):
    fig, axes = plt.subplots(
        2, len(designs), figsize=(6 * len(designs), 6.8), layout="constrained"
    )
    for col, (title, folder) in enumerate(designs):
        g, (x, y, z), mask, f = load(folder, "wind100")
        j = np.argmin(abs(x - 16.8))
        fluid = mask[:, :, j] != 1
        for row, (left, right, bottom, top) in enumerate(
            [(-112, 117, 1.5, 62), (-94, -55, 2, 39)]
        ):
            ax = axes[row, col]
            xx = np.arange(left, right + 0.1, 0.2)
            hh = np.arange(bottom, top + 0.1, 0.2)
            coords = np.array(
                np.meshgrid((hh - z[0]) / g["dx"], (xx - y[0]) / g["dx"], indexing="ij")
            )
            weights = map_coordinates(fluid.astype(float), coords, order=1)
            p = map_coordinates(f[:, :, j, 3] * fluid, coords, order=1) / np.maximum(
                weights, 1e-8
            )
            im = ax.pcolormesh(
                xx,
                hh,
                np.ma.masked_where(weights < 1e-7, p),
                vmin=-465,
                vmax=465,
                cmap="RdBu_r",
                shading="nearest",
            )
            zi = np.flatnonzero((z > bottom - 2) & (z < top + 2))
            yi = np.flatnonzero((y > left - 2) & (y < right + 2))
            sub = np.ix_(zi, yi)
            uy, uz = [np.ma.array(f[:, :, j, k][sub], mask=~fluid[sub]) for k in (1, 2)]
            ax.streamplot(
                y[yi],
                z[zi],
                uy,
                uz,
                color="#27343e",
                density=1.35,
                linewidth=0.55,
                arrowsize=0.75,
            )
            solid = cad_yz(folder, x[j], xx, hh)
            rgba = np.zeros((*solid.shape, 4))
            rgba[:, :, :3] = [0.18, 0.22, 0.25]
            rgba[:, :, 3] = solid
            ax.imshow(
                rgba,
                extent=(xx[0] - 0.1, xx[-1] + 0.1, hh[0] - 0.1, hh[-1] + 0.1),
                origin="lower",
                zorder=4,
                interpolation="nearest",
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
                ax.set_title(title)
                ax.plot([-60, -60], [30, 50], color="#f9ae21", lw=2)
    fig.colorbar(
        im, ax=axes, label="Mean gauge pressure (Pa)", shrink=0.8, extend="both"
    )
    fig.suptitle(
        "Vertical section at X = 16.8 mm  ·  100 km/h wind →  ·  fan off", weight="bold"
    )
    fig.supxlabel(
        "Lower panels enlarge the windward lid and curb. Orange marks the over-lid flow measurement.",
        fontsize=10,
    )
    fig.savefig(destination, dpi=160)
    plt.close(fig)


def over_lid(folder, half=False):
    g, (x, y, z), _, field = load(folder, "wind100", half=half)
    # Streamwise volume flux at y=-60 mm, x=-40..40, z=30..50 mm.
    step = 0.5
    xx, zz = np.meshgrid(
        np.arange(-40 + step / 2, 40, step), np.arange(30 + step / 2, 50, step)
    )
    coords = [
        (zz - z[0]) / g["dx"],
        np.full_like(xx, (-60 - y[0]) / g["dx"]),
        (xx - x[0]) / g["dx"],
    ]
    flux = map_coordinates(field[:, :, :, 1], coords, order=1).sum() * step**2 * 0.0036
    return flux


if __name__ == "__main__":
    lip_check()
    vertical(cases, out / "Vent-lid-vertical.png")
    horizontal(cases, out / "Vent-lid-horizontal.png", height=24)
    for _, folder in cases:
        for path in [folder, Path(str(folder) + "-coarse")]:
            full = over_lid(path)
            first = over_lid(path, True)
            print(path, full, first, 2 * full - first)
