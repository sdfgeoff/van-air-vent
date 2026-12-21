"""Plot two orthogonal CFD sections using the stored lattice boundary links."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Positive members of the nine opposite-direction pairs in geometry.rs.
PAIRS = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0),
                  (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)])


def plot_section(ax, run, normal, requested, bounds, stride, limit):
    grid = json.loads((run / "grid.json").read_text())
    dx = grid["dx"]
    shape = (grid["nz"], grid["ny"], grid["nx"])
    axes = [origin + dx * np.arange(n) for origin, n in zip(grid["origin"], shape[::-1])]
    k = np.argmin(abs(axes[normal] - requested))
    plane = [slice(None)] * 3
    plane[2 - normal] = k

    def section(filename, dtype, extra=()):
        return np.memmap(run / filename, dtype, "r", shape=shape + extra)[tuple(plane)]

    field = section("field.bin", "<f4", (4,))
    solid = section("mask.bin", "u1") == 1
    links = section("wall-links.bin", "u1", (20,))
    horizontal, vertical = [i for i in range(3) if i != normal]
    x, y = np.meshgrid(axes[horizontal], axes[vertical])
    xmin, xmax, ymin, ymax = bounds
    visible = (x >= xmin-dx) & (x <= xmax+dx) & (y >= ymin-dx) & (y <= ymax+dx)
    fluid = visible & ~solid
    # Only mark actual samples. An entire colored cell would extend through
    # walls that pass between adjacent fluid nodes.
    artist = ax.scatter(x[fluid], y[fluid], c=field[..., 3][fluid], marker="s",
                        s=7 if normal == 0 else 1, linewidths=0, cmap="RdBu_r",
                        vmin=-limit, vmax=limit)
    iy, ix = np.indices(solid.shape)
    arrows = fluid & (ix % stride == 0) & (iy % stride == 0)
    ax.quiver(x[arrows], y[arrows], field[..., horizontal][arrows],
              field[..., vertical][arrows], angles="xy", scale_units="xy",
              scale=8 if normal == 0 else 3, width=.003, color="#252b32")
    for pair, direction in enumerate(PAIRS):
        if direction[normal]:
            continue
        for reverse, sign in enumerate((-1, 1)):
            hx, vy = sign * direction[[horizontal, vertical]]
            code = links[..., 2 * pair + reverse]
            # Shader defaults to halfway bounce-back for an unencoded solid
            # neighbour (e.g. the idealized roof). Avoid wrapping grid edges.
            inside = (ix+hx >= 0) & (ix+hx < solid.shape[1]) & (iy+vy >= 0) & (iy+vy < solid.shape[0])
            rows, cols = np.where(fluid & inside)
            values = code[rows, cols]
            hit = (values != 0) | solid[rows+vy, cols+hx]
            rows, cols, values = rows[hit], cols[hit], values[hit].astype(float)
            fraction = np.where(values == 0, .5, (values-1)/252)
            ax.scatter(x[rows, cols]+dx*hx*fraction, y[rows, cols]+dx*vy*fraction,
                       s=2 if normal == 0 else .4, c="#101610", linewidths=0)
    ax.set(xlim=(xmin, xmax), ylim=(ymin, ymax), aspect="equal",
           xlabel=('Downwind' if normal == 0 else 'Across wind') + ' (mm)')
    return artist, axes[normal][k]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--run", nargs=2, metavar=("LABEL", "DIRECTORY"), action="append", required=True)
    cli.add_argument("--x", type=float, default=34.6)
    cli.add_argument("--z", type=float, default=12)
    cli.add_argument("--pressure-limit", type=float, default=500)
    cli.add_argument("--vertical-bounds", nargs=4, type=float, default=(-92, -40, 0, 35))
    cli.add_argument("--horizontal-bounds", nargs=4, type=float, default=(-100, 100, -100, 100))
    args = cli.parse_args()
    fig, panels = plt.subplots(2, len(args.run), squeeze=False, figsize=(4*len(args.run)+1, 8),
                               layout="constrained")
    for col, (name, folder) in enumerate(args.run):
        for row, (normal, coord, bounds, stride) in enumerate([
                (0, args.x, args.vertical_bounds, 2), (2, args.z, args.horizontal_bounds, 7)]):
            ax = panels[row, col]
            im, actual = plot_section(ax, Path(folder), normal, coord, bounds, stride, args.pressure_limit)
            ax.set_title(f"{name}\n{'x' if row == 0 else 'z'} = {actual:g} mm")
            if col == 0:
                ax.set_ylabel(('Height' if row == 0 else 'Downwind') + ' (mm)')
    fig.suptitle("Mean pressure at fluid nodes and in-plane velocity arrows\n"
                 "Black dots show the wall positions used on in-plane lattice links.")
    fig.colorbar(im, ax=panels.ravel().tolist(), label="Mean gauge pressure (Pa)", shrink=.7)
    fig.savefig(args.output, dpi=180)


if __name__ == "__main__":
    main()
