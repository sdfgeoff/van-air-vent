"""Postprocess time-averaged SI fields and create sections and an offline viewer."""

import base64
import gzip
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

ROOT = Path(__file__).resolve().parent
CASES = {
    "intake": "Still air · intake",
    "outlet": "Still air · exhaust",
    "wind20": "20 km/h · fan off",
    "wind50": "50 km/h · fan off",
    "wind100": "100 km/h · fan off",
}


def load(folder, case, half=False):
    g = json.loads((folder / "grid.json").read_text())
    mask = np.fromfile(folder / "mask.bin", "u1").reshape(g["nz"], g["ny"], g["nx"])
    f = np.memmap(
        folder / (case + ".bin" + (".half" if half else "")),
        dtype="<f4",
        mode="r",
        shape=(*mask.shape, 4),
    )
    coords = [
        o + g["dx"] * np.arange(n)
        for o, n in zip(g["origin"], [g["nx"], g["ny"], g["nz"]])
    ]
    return g, coords, mask, f


def pressure_scale(case):
    return 15 if not case.startswith("wind") else 0.5 * 1.2 * (int(case[4:]) / 3.6) ** 2


def metrics(folder, case, half=False):
    g, (x, y, z), m, f = load(folder, case, half)
    ix = np.argmin(abs(z))
    r = np.hypot(x[None, :], y[:, None])
    uz = f[ix, :, :, 2][(r < 50) & (m[ix] != 1)]
    disk = f[m == 2]
    factor = g["dx"] ** 2 * 0.0036
    return {
        "Qroof": float(uz.sum() * factor),
        "Qfan": float(disk[:, 2].sum() * factor),
        "Qup": float(uz.clip(0).sum() * factor),
        "Qdown": float(-uz.clip(max=0).sum() * factor),
        "max_speed": float(np.linalg.norm(f[::2, ::2, ::2, :3], axis=-1).max()),
    }


def section(ax, fig, case, folder, detail=False):
    g, (x, y, z), mask, f = load(folder, case)
    # Offset centre plane to avoid cutting through a lid mounting screw.
    j = np.argmin(abs(x - 16))
    m = mask[:, :, j] == 1
    p, uy, uz = [np.ma.masked_array(f[:, :, j, k], mask=m) for k in (3, 1, 2)]
    ext = [
        y[0] - g["dx"] / 2,
        y[-1] + g["dx"] / 2,
        z[0] - g["dx"] / 2,
        z[-1] + g["dx"] / 2,
    ]
    scale = pressure_scale(case)
    cmap = plt.colormaps["RdBu_r"].copy()
    cmap.set_bad("#30373e")
    im = ax.imshow(
        p,
        cmap=cmap,
        norm=Normalize(-scale, scale),
        origin="lower",
        extent=ext,
        interpolation="nearest",
        aspect="equal",
    )
    ax.streamplot(
        y,
        z,
        uy,
        uz,
        color="#17242c",
        density=(2.7, 1.25),
        linewidth=0.52,
        arrowsize=0.75,
        minlength=0.025,
        broken_streamlines=True,
    )
    ax.set(
        xlim=(-111, -45) if detail else (-130, 155),
        ylim=(-1, 34) if detail else (-48, 69),
    )
    ax.set_title(CASES[case], loc="left", weight="bold", fontsize=11)
    ax.set_xlabel("Along roof / mm", fontsize=8)
    ax.set_ylabel("Height / mm", fontsize=8)
    ax.tick_params(labelsize=8)
    cb = fig.colorbar(im, ax=ax, shrink=0.76, pad=0.012, extend="both")
    cb.ax.tick_params(labelsize=7)
    cb.set_label("Gauge pressure / Pa", size=8)


def b64(data):
    return base64.b64encode(gzip.compress(data, compresslevel=6, mtime=0)).decode()


def sample_field(folder, case):
    g, (x, y, z), m, f = load(folder, case)
    # Keep full vertical resolution and subsample horizontally for portable viewing.
    slices = []
    for a, lo, hi, stride in [(z, -52, 76, 1), (y, -132, 164, 2), (x, -113, 113, 2)]:
        inds = np.flatnonzero((a >= lo) & (a <= hi))
        slices.append(slice(inds[0], inds[-1] + 1, stride))
    sz, sy, sx = slices
    mask = m[sz, sy, sx]
    data = np.array(f[sz, sy, sx])
    scales = np.max(np.abs(data), axis=(0, 1, 2))
    scales = np.maximum(scales, 0.001)
    q = np.rint(126 * np.sign(data) * np.sqrt(np.abs(data) / scales)).astype("i1")
    q[mask == 1] = -128
    return {
        "shape": list(mask.shape),
        "origin": [x[sx][0], y[sy][0], z[sz][0]],
        "spacing": [2 * g["dx"], 2 * g["dx"], g["dx"]],
        "scales": scales.tolist(),
        "limit": pressure_scale(case),
        "name": CASES[case],
        "data": b64(q.tobytes()),
    }


def make(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    fig, axs = plt.subplots(3, 2, figsize=(14, 9), layout="constrained")
    for ax, case in zip(axs.flat, CASES):
        section(ax, fig, case, folder)
    axs.flat[-1].axis("off")
    axs.flat[-1].text(
        0.02,
        0.82,
        "How to read the sections",
        weight="bold",
        size=14,
        transform=axs.flat[-1].transAxes,
    )
    axs.flat[-1].text(
        0.02,
        0.65,
        "Solid walls are charcoal. Arrows follow in-plane mean air velocity.\nRed is above ambient pressure; blue is below. Each colour bar is in Pa.\nWind travels left to right, parallel to the roof ridges.\nStill-air fan cases use a nominal ±15 Pa actuator head.\nNo insect mesh or liquid water is modelled.",
        va="top",
        size=10,
        linespacing=1.65,
        transform=axs.flat[-1].transAxes,
    )
    fig.suptitle("Revision W   /   Air around the roof vent", size=19, weight="bold")
    fig.savefig(out / "Vent-W-flow-sections.png", dpi=160)
    plt.close(fig)
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), layout="constrained")
    for ax, case in zip(axes, ["outlet", "wind100"]):
        section(ax, fig, case, folder, True)
    fig.suptitle(
        "Windward curb lip and drip edge   /   1.6 mm grid", size=16, weight="bold"
    )
    fig.savefig(out / "Vent-W-lip-detail.png", dpi=150)
    plt.close(fig)
    cases = {case: sample_field(folder, case) for case in CASES}
    template = (ROOT / "viewer.html").read_text()
    (out / "Vent-W-flow-viewer.html").write_text(
        template.replace("/*FIELD_DATA*/ {}", json.dumps(cases, separators=(",", ":")))
    )


if __name__ == "__main__":
    import sys

    make(Path(sys.argv[1]), Path(sys.argv[2]))
