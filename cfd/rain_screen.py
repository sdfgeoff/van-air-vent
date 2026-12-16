"""Trace first impacts of point droplets through time-averaged 100 km/h fields."""

from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import brentq
from vtkmodules.vtkCommonCore import reference
from vtkmodules.vtkCommonDataModel import vtkStaticCellLocator
from vtkmodules.vtkFiltersCore import vtkAppendPolyData
from vtkmodules.vtkIOGeometry import vtkSTLReader

from case_parts import installed_stls
from results import load


def drag(speed, diameter):
    re = diameter * speed / 1.5e-5
    cd_re = np.where(re < 1000, 24 * (1 + 0.15 * re**0.687), 0.44 * re)
    return 0.75 * 1.2 / 1000 * 1.5e-5 / diameter**2 * cd_re


def simulate(
    folder,
    spray=False,
    traces=False,
    gallery_radius=74,
    crest_impacts=False,
    seam_report=False,
    crest_radius=72.3,
):
    grid, _, _, field = load(folder, "wind100")
    velocity = [np.ascontiguousarray(field[..., k]) for k in range(3)]
    mesh = vtkAppendPolyData()
    for file in installed_stls(folder):
        reader = vtkSTLReader()
        reader.SetFileName(str(file))
        reader.Update()
        mesh.AddInputData(reader.GetOutput())
    mesh.Update()
    bounds = mesh.GetOutput().GetBounds()
    heading = np.radians(grid.get("heading_deg", 90 if "yaw" in folder.name else 0))
    wall = vtkStaticCellLocator()
    wall.SetDataSet(mesh.GetOutput())
    wall.BuildLocator()
    hit_t, hit_pos, param, sub, cell = (
        reference(0.0),
        [0.0] * 3,
        [0.0] * 3,
        reference(0),
        reference(0),
    )
    for diameter in (0.00005, 0.0001, 0.0005, 0.0015):
        if traces and diameter != 0.0005:
            continue
        fall = brentq(lambda v, d: drag(v, d) * v - 9.81, 0, 20, args=(diameter,))
        x, z = np.meshgrid(np.linspace(-103, 103, 53), np.linspace(2, 62, 31))
        pos = np.column_stack((x.ravel(), np.full(x.size, -130.0), z.ravel()))
        vel = np.tile((0, 100 / 3.6, -fall), (len(pos), 1))
        if spray:
            # Sensitivity case, not a prediction of splash production: a sheet
            # of spray leaves a wet roof 125 mm upstream at a range of angles.
            x, vz = np.meshgrid(np.linspace(-100, 100, 53), np.linspace(0.5, 7.0, 31))
            pos = np.column_stack(
                (x.ravel(), np.full(x.size, -125.0), np.full(x.size, 2.0))
            )
            vel = np.column_stack((np.zeros(x.size), np.full(x.size, 15.0), vz.ravel()))
        if traces:
            take = np.arange(30, x.size, 53 * 2)
            pos, vel = pos[take], vel[take]
            ids = np.arange(len(pos))
            paths = [[point.copy()] for point in pos]
        entered = crossed = wet = crest_hits = 0
        seen = np.zeros(len(pos), dtype=bool)
        near = seen.copy()
        seam_seen = seen.copy()
        seam_count = 0
        dt = 0.000025
        for _ in range(2400):
            if not len(pos):
                break
            coords = ((pos - grid["origin"]) / grid["dx"]).T[::-1]
            air = np.stack(
                [map_coordinates(v, coords, order=1, mode="nearest") for v in velocity],
                axis=1,
            )
            slip = air - vel
            vel += dt * slip * drag(np.linalg.norm(slip, axis=1), diameter)[:, None]
            vel[:, 2] -= 9.81 * dt
            end = pos + 1000 * dt * vel
            r = np.hypot(end[:, 0], end[:, 1])
            across = np.abs(end[:, 0] * np.cos(heading) + end[:, 1] * np.sin(heading))
            solid = ((r >= 50) & (end[:, 2] <= 1.5)) | (
                (across >= 77.5) & (across <= 102.5) & (end[:, 2] <= 7)
            )
            # Reject a segment only when both endpoints lie outside the same
            # bounding plane. The detailed test uses the actual CAD triangles.
            near_cad = (np.minimum(pos[:, 2], end[:, 2]) <= bounds[5]) & ~solid
            for axis in range(2):
                near_cad &= (
                    np.minimum(pos[:, axis], end[:, axis]) <= bounds[axis * 2 + 1]
                )
                near_cad &= np.maximum(pos[:, axis], end[:, axis]) >= bounds[axis * 2]
            for i in np.flatnonzero(near_cad):
                solid[i] = wall.IntersectWithLine(
                    pos[i], end[i], 1e-6, hit_t, hit_pos, param, sub, cell
                )
                if (crest_impacts or seam_report) and solid[i]:
                    hx, hy, hz = hit_pos
                    if 65 <= np.hypot(hx, hy) <= crest_radius and 12 <= hz <= 15.88:
                        crest_hits += 1
            # An airborne arrival at a low annulus outside the flange is a
            # near-seam exposure indicator. It does not measure joint leakage.
            seam = (
                (r < 75.5)
                & (r >= 73.5)
                & (end[:, 2] > 1.5)
                & (end[:, 2] < 4.2)
                & ~solid
            )
            seam_count += np.count_nonzero(seam & ~seam_seen)
            seam_seen |= seam
            gallery = (r < gallery_radius) & (end[:, 2] < 24) & ~solid
            wet += np.count_nonzero(gallery & ~near)
            near |= gallery
            under = (r < 62) & (end[:, 2] < 27.5) & (end[:, 2] > 15.87) & ~solid
            crossed += np.count_nonzero(under & ~seen)
            seen |= under
            inside = (r < 50) & (end[:, 2] <= 0) & ~solid
            entered += np.count_nonzero(inside)
            keep = (
                ~solid
                & ~inside
                & (end[:, 1] < 138)
                & (end[:, 2] < 95)
                & (np.abs(end[:, 0]) < 145)
            )
            if traces:
                for idx, point in zip(ids, end):
                    paths[idx].append(point.copy())
                ids = ids[keep]
            seam_seen = seam_seen[keep]
            pos, vel, seen, near = end[keep], vel[keep], seen[keep], near[keep]
        if traces:
            return [np.array(path) for path in paths]
        if seam_report:
            print(
                f"{folder.name},{diameter * 1000:g},{x.size},{seam_count},{crest_hits},{entered},{len(pos)}",
                flush=True,
            )
            continue
        if crest_impacts:
            print(
                f"{folder.name},{'spray' if spray else 'rain'},{diameter * 1000:g},{x.size},{crest_hits}",
                flush=True,
            )
            continue
        print(
            f"{folder.name},{'spray' if spray else 'rain'},{diameter * 1000:g},{x.size},{wet},{crossed},{entered},{len(pos)}",
            flush=True,
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--spray", action="store_true")
    parser.add_argument("--gallery-radius", type=float, default=74)
    parser.add_argument("--crest-impacts", action="store_true")
    parser.add_argument("--crest-radius", type=float, default=72.3)
    parser.add_argument("--seam-report", action="store_true")
    args = parser.parse_args()
    for folder in args.folders:
        simulate(
            folder,
            args.spray,
            gallery_radius=args.gallery_radius,
            crest_impacts=args.crest_impacts,
            seam_report=args.seam_report,
            crest_radius=args.crest_radius,
        )
