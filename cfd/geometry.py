"""Voxelize the assembled FreeCAD solids. Cell codes: air, solid, fan disk."""

import itertools
import json
import sys
from pathlib import Path

import FreeCAD as App
import MeshPart
import numpy as np
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkImagingStencil import (
    vtkImageStencilToImage,
    vtkPolyDataToImageStencil,
)
from vtkmodules.vtkIOGeometry import vtkSTLReader

from wall_links import write_links

out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
if "--undercut" in sys.argv and (
    {"--surface", "--channel", "--smooth-channel"} & set(sys.argv)
):
    sys.exit(
        "Use --channel for a recessed CAD surface, or --undercut for the original mask-only geometry."
    )
(out / "wall-links.bin").unlink(missing_ok=True)
dx = float(sys.argv[2])
nx, ny, nz = [round(length / dx) for length in (320, 420, 160)]
origin = [-(nx - 1) * dx / 2, -175 + dx / 2, -52 + dx / 2]
z, y, x = np.ogrid[:nz, :ny, :nx]
x = origin[0] + dx * x
y = origin[1] + dx * y
z = origin[2] + dx * z
r = np.hypot(x, y)
mask = np.zeros((nz, ny, nx), dtype=np.uint8)
# Roof and bedding layer: close the sheet even on a mesh coarser than the sheet.
roof = (z >= -dx / 2) & (z < 1.5)
mask[np.broadcast_to(roof & (r >= 50), mask.shape)] = 1
for side in (-1, 1):
    ridge = (side * x >= 77.5) & (side * x <= 102.5) & (z >= 0) & (z < 7)
    mask[np.broadcast_to(ridge, mask.shape)] = 1
printed = np.zeros_like(mask, dtype=bool)
stls = []
doc = App.openDocument(str(Path("../revision-W/Vent-W.FCStd").resolve()))
for name in ("Curb", "Lid", "UpperRing", "FairingTip", "InternalMount", "ScreenGuard"):
    stl = out / (name + ".stl")
    shape = doc.getObject(name).Shape
    if name == "Curb" and ({"--channel", "--smooth-channel"} & set(sys.argv)):
        import Part

        # Revolve the outer void. Its flat ceiling is 12 mm above the roof.
        V = App.Vector
        curve = Part.BezierCurve()
        curve.setPoles([V(72, 0, 5), V(66, 0, 5), V(66, 0, 8), V(66, 0, 10)])
        shoulder = Part.BezierCurve()
        shoulder.setPoles([V(66, 0, 10), V(66, 0, 12), V(68, 0, 12), V(69, 0, 12)])
        corners = [V(69, 0, 12), V(90, 0, 12), V(90, 0, 5), V(72, 0, 5)]
        edges = [
            curve.toShape(),
            shoulder.toShape(),
            *[Part.makeLine(a, b) for a, b in itertools.pairwise(corners)],
        ]
        if "--smooth-channel" in sys.argv:
            # Extend both blends tangentially onto the original straight flanks.
            bottom = V(71.8, 0, 4.2)
            top = V(70.55 + 1.3 * (13.8 - 6.55) / 7.9, 0, 13.8)
            floor = Part.BezierCurve()
            floor.setPoles(
                [bottom, bottom + V(-1.4, 0, 0.9), V(66, 0, 5.5), V(66, 0, 10)]
            )
            crest = Part.BezierCurve()
            crest.setPoles([V(69, 0, 12), V(70.25, 0, 12), top - V(0.13, 0, 0.79), top])
            corners = [top, V(90, 0, top.z), V(90, 0, bottom.z), bottom]
            edges = [
                floor.toShape(),
                shoulder.toShape(),
                crest.toShape(),
                *[Part.makeLine(a, b) for a, b in itertools.pairwise(corners)],
            ]
        shape = shape.cut(
            Part.Face(Part.Wire(edges)).revolve(V(0, 0, 0), V(0, 0, 1), 360)
        )
        if "--smooth-channel" in sys.argv:
            assert shape.isValid() and len(shape.Solids) == 1
            shape.exportStep(str(out / "Smooth-Curb.step"))
    if name == "Lid" and (
        {"--round-lid", "--full-round-lid", "--flared-lid"} & set(sys.argv)
    ):
        import math

        import Part

        V = App.Vector

        def v(r, z):
            return App.Vector(r, 0, z)

        def bend(r, corner_z, radius):
            center = r - radius, corner_z - radius * math.tan(math.pi / 8)
            return [
                v(center[0] + radius * math.cos(a), center[1] + radius * math.sin(a))
                for a in (0, math.pi / 8, math.pi / 4)
            ]

        flare = "--flared-lid" in sys.argv
        if "--full-round-lid" in sys.argv or flare:
            # Quarter circles tangent to both the top and the vertical skirt.
            join = 70.0

            angle = math.radians(18) if flare else 0.0

            def quarter(radius, top, start_angle):
                return [
                    v(71 + radius * math.cos(t), top - radius + radius * math.sin(t))
                    for t in (start_angle, (start_angle + math.pi / 2) / 2, math.pi / 2)
                ]

            outer, inner = quarter(14.4, 30.0, angle), quarter(11.6, 27.5, angle)
            start, end = v(join, 30), v(join, 27.5)
            filename = "Full-Round-Lid.step"
        else:
            join = 80.0
            filename = "Rounded-Lid.step"
            outer = bend(85.4, 85.1071 + 21.8771 - 85.4, 10.0)
            inner = bend(82.6, 20.68, 7.2)
            start, end = v(80, 85.1071 + 21.8771 - 80), v(80, 82.6 + 20.68 - 80)
        a, b = v(85.4, 12.9), v(82.6, 12.9)
        bottom = v(84, 11.5)
        if flare:
            # Parallel tangents to the crown join a rolled tip at the old drip height.
            c, s = math.cos(angle), math.sin(angle)
            tip = (2.8 - 0.3 * s) / 2
            cz = 11.5 + tip
            cr = 71 + (14.4 - tip + (15.6 - cz) * s) / c
            a, b = v(cr + tip * c, cz + tip * s), v(cr - tip * c, cz - tip * s)
            bottom = v(cr, 11.5)
            filename = "Flared-Lid.step"
        section = Part.Wire(
            [
                Part.makeLine(start, outer[2]),
                Part.Arc(*outer[::-1]).toShape(),
                Part.makeLine(outer[0], a),
                Part.Arc(a, bottom, b).toShape(),
                Part.makeLine(b, inner[0]),
                Part.Arc(*inner).toShape(),
                Part.makeLine(inner[2], end),
                Part.makeLine(end, start),
            ]
        )
        ring = Part.Face(section).revolve(V(), V(0, 0, 1), 360)
        shape = (
            shape.common(Part.makeCylinder(join, 60, V(0, 0, -20)))
            .fuse(ring)
            .removeSplitter()
        )
        assert shape.isValid() and len(shape.Solids) == 1
        shape.exportStep(str(out / filename))
    stls.append(stl)
    MeshPart.meshFromShape(
        Shape=shape, LinearDeflection=0.08, AngularDeflection=0.14
    ).write(str(stl))
    read = vtkSTLReader()
    read.SetFileName(str(stl))
    stencil = vtkPolyDataToImageStencil()
    stencil.SetInputConnection(read.GetOutputPort())
    stencil.SetOutputOrigin(*origin)
    stencil.SetOutputSpacing(dx, dx, dx)
    stencil.SetOutputWholeExtent(0, nx - 1, 0, ny - 1, 0, nz - 1)
    image = vtkImageStencilToImage()
    image.SetInputConnection(stencil.GetOutputPort())
    image.SetInsideValue(1)
    image.SetOutsideValue(0)
    image.SetOutputScalarTypeToUnsignedChar()
    image.Update()
    solid = (
        vtk_to_numpy(image.GetOutput().GetPointData().GetScalars()).reshape(mask.shape)
        > 0
    )
    if name == "Curb" and "--undercut" in sys.argv:
        # Hypothetical outer-wall recess; preserve crest, flange and screen seat.
        phase = np.clip((z - 5) / 10, 0, 1)
        limit = 71.5 - 3 * np.sin(np.pi * phase) ** 2
        solid &= ~((z > 5) & (z < 15) & (r > limit))
    printed |= solid & (mask == 0)
    mask[solid] = 1
# Seal screw passages occupied by installed hardware.
for rr, count, lo, hi in [(62.5, 8, -11, 7), (42.5, 4, 2.55, 18), (0, 1, 2.55, 18)]:
    for theta in np.arange(count) * 2 * np.pi / count:
        mask[
            (np.hypot(x - rr * np.cos(theta), y - rr * np.sin(theta)) < 3)
            & (z >= lo)
            & (z <= hi)
        ] = 1
# Generic actuator annulus; no proprietary impeller geometry. Seal fan frame to mount.
frame = (np.maximum(abs(x), abs(y)) <= 60) & (r >= 56)
mask[(frame | (r < 21)) & (z >= -38) & (z < -10.5)] = 1
disk = (z >= -26) & (z < -26 + dx)
mask[(r >= 21) & (r < 56) & disk & (mask == 0)] = 2
if "--surface" in sys.argv:
    write_links(out, printed, mask, origin, dx, stls)
mask.tofile(out / "mask.bin")
(out / "grid.json").write_text(
    json.dumps({"nx": nx, "ny": ny, "nz": nz, "origin": origin, "dx": dx})
)
print(nx, ny, nz, "solid fraction", np.mean(mask == 1), "disk cells", np.sum(mask == 2))
