"""Compute fluid-to-solid link crossings against the tessellated printed solids."""

import numpy as np
from vtkmodules.vtkCommonCore import reference
from vtkmodules.vtkCommonDataModel import vtkGenericCell, vtkStaticCellLocator
from vtkmodules.vtkFiltersCore import vtkAppendPolyData
from vtkmodules.vtkIOGeometry import vtkSTLReader

# Incoming directions in the same order as the WGSL lattice.
DIRECTIONS = [
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, -1, 0),
    (1, 0, 1),
    (1, 0, -1),
    (0, 1, 1),
    (0, 1, -1),
]


def write_links(folder, printed, mask, origin, dx, stls):
    geometry = vtkAppendPolyData()
    for path in stls:
        reader = vtkSTLReader()
        reader.SetFileName(str(path))
        reader.Update()
        geometry.AddInputData(reader.GetOutput())
    geometry.Update()
    locator = vtkStaticCellLocator()
    locator.SetDataSet(geometry.GetOutput())
    locator.BuildLocator()
    fraction, sub, index = reference(0.0), reference(0), reference(0)
    point, coords, cell = [0.0] * 3, [0.0] * 3, vtkGenericCell()
    # Four 8-bit fractions per GPU word. Zero means halfway fallback.
    packed = np.zeros((*mask.shape, 20), dtype=np.uint8)
    fluid = mask != 1
    fluid[[0, -1], :, :] = False
    fluid[:, [0, -1], :] = False
    fluid[:, :, [0, -1]] = False
    count = 0
    for pair, direction in enumerate(DIRECTIONS):
        for reverse in (0, 1):
            velocity = np.array(direction) * (1 - 2 * reverse)
            hits = fluid & np.roll(printed, velocity[::-1], axis=(0, 1, 2))
            indices = np.argwhere(hits)
            begin = indices[:, ::-1] * dx + origin
            end = begin - velocity * dx
            for (z, y, x), a, b in zip(indices, begin, end):
                if locator.IntersectWithLine(
                    a, b, 1e-9, fraction, point, coords, sub, index, cell
                ):
                    packed[z, y, x, 2 * pair + reverse] = 1 + round(
                        np.clip(float(fraction), 0, 1) * 252
                    )
                    count += 1
    packed.tofile(folder / "wall-links.bin")
    print(count, "CAD wall intersections")
