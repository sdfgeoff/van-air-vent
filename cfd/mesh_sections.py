"""Export the windward lip section directly from the archived solver masks."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np
import trimesh

out = Path("results")
grid = json.loads(Path("runs/fine/grid.json").read_text())
dx = grid["dx"]
x, y, z = [
    o + dx * np.arange(grid[n]) for o, n in zip(grid["origin"], ("nx", "ny", "nz"))
]
j = np.argmin(abs(x - 16))
height = (z >= 0) & (z < 32)
width = (y >= -92) & (y < -45)
profiles = []
for directory in ("fine", "undercut"):
    mask = np.fromfile(Path("runs") / directory / "mask.bin", "u1").reshape(
        len(z), len(y), len(x)
    )
    profiles.append(mask[:, :, j][height][:, width] == 1)
base, recessed = profiles
removed = base & ~recessed
assert removed.any() and not (recessed & ~base).any()
h, v = y[width], z[height]
colors = ["#faf9f4", "#345561", "#df792c"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), layout="constrained", sharey=True)
for ax, cells, name in zip(axes, profiles, ("Revision W", "Undercut")):
    classes = cells.astype(int) + (cells & removed)
    bounds = [h[0] - dx / 2, h[-1] + dx / 2, v[0] - dx / 2, v[-1] + dx / 2]
    ax.imshow(
        classes,
        origin="lower",
        extent=bounds,
        vmin=0,
        vmax=2,
        cmap=ListedColormap(colors),
        interpolation="nearest",
    )
    for coord in h - dx / 2:
        ax.axvline(coord, color="#809291", alpha=0.28, lw=0.5)
    for coord in v - dx / 2:
        ax.axhline(coord, color="#809291", alpha=0.28, lw=0.5)
    ax.set(xlabel="Along roof (mm)", title=name, xlim=bounds[:2], ylim=bounds[2:])
    ax.annotate("Lid", (-77, 26), color="white")
    ax.annotate("Curb", (-56, 5), color="white")
    # Export in metres, with glTF Y up, as a one-cell-thick solid section.
    scene = trimesh.Scene()
    for label, colour, class_id in (
        ("Solid", colors[1], 1),
        ("Removed in variant", colors[2], 2),
    ):
        parts = []
        for iz, iy in np.argwhere(classes == class_id):
            block = trimesh.creation.box(extents=(dx * 0.001,) * 3)
            block.apply_translation([h[iy] * 0.001, v[iz] * 0.001, 0])
            parts.append(block)
        if parts:
            mesh = trimesh.util.concatenate(parts)
            mesh.visual.face_colors = trimesh.visual.color.hex_to_rgba(colour)
            scene.add_geometry(mesh, node_name=label)
    file = out / ("Lip-" + name.replace(" ", "-") + ".glb")
    scene.export(file)
    restored = trimesh.load_scene(file)
    assert np.allclose(restored.bounds, scene.bounds)
axes[0].set_ylabel("Height above roof (mm)")
fig.suptitle(
    f"Windward curb and lid at X = {x[j]:.1f} mm  |  each square is {dx} mm",
    weight="bold",
)
axes[0].legend(
    handles=[Patch(color=colors[2], label="Material removed in undercut")],
    loc="upper right",
    fontsize=8,
)
fig.savefig(out / "Vent-W-lip-mesh.png", dpi=180)
