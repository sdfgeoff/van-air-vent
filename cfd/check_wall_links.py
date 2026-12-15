"""Check a curved wall against analytic intersections and exercise the GPU path."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkIOGeometry import vtkSTLWriter

from wall_links import DIRECTIONS, write_links


def check(folder):
    radius = 7.35
    side = 24
    origin = -np.array([11.75, 11.6, 11.8])
    z, y, x = np.indices((side, side, side))
    pos = np.stack((x, y, z), axis=-1) + origin
    solid = np.linalg.norm(pos, axis=-1) < radius
    sphere = vtkSphereSource()
    sphere.SetRadius(radius)
    sphere.SetPhiResolution(360)
    sphere.SetThetaResolution(480)
    writer = vtkSTLWriter()
    writer.SetInputConnection(sphere.GetOutputPort())
    writer.SetFileName(str(folder / "sphere.stl"))
    writer.Write()
    solid.astype("u1").tofile(folder / "mask.bin")
    write_links(folder, solid, solid, origin, 1.0, [folder / "sphere.stl"])
    encoded = np.fromfile(folder / "wall-links.bin", "u1").reshape(side, side, side, 20)
    count = 0
    for pair, d in enumerate(DIRECTIONS):
        for sign in (0, 1):
            vel = np.array(d) * (1 - 2 * sign)
            hit = ~solid & np.roll(solid, vel[::-1], axis=(0, 1, 2))
            code = encoded[:, :, :, 2 * pair + sign][hit]
            pts = pos[hit]
            # Solve |p - q v|² = r² for the nearer crossing.
            b = pts @ vel
            q = (
                b
                - np.sqrt(b * b - (vel @ vel) * (np.sum(pts * pts, axis=1) - radius**2))
            ) / (vel @ vel)
            assert np.all(code > 0)
            assert np.max(np.abs((code.astype(float) - 1) / 252 - q)) < 0.01
            count += len(q)

    def run(name, surface):
        args = [
            "target/release/vent-flow",
            folder,
            side,
            side,
            side,
            1.0,
            origin[2],
            8,
            0,
            127,
            folder / name,
            63,
        ]
        subprocess.run(
            [*map(str, args), *(["--surface"] if surface else [])], check=True
        )
        return np.fromfile(folder / name, "<f4")

    straight = run("baseline", False)
    curved = run("curved", True)
    assert np.isfinite(curved).all() and not np.array_equal(straight, curved)
    encoded[encoded > 0] = 127
    encoded.tofile(folder / "wall-links.bin")
    assert np.array_equal(straight, run("midpoint", True))
    print(
        f"{count} sphere intersections checked; forced GPU midpoint field matches baseline exactly."
    )


if __name__ == "__main__":
    with TemporaryDirectory(dir=Path.cwd()) as directory:
        check(Path(directory))
