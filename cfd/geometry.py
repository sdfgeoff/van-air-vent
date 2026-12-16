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

from case_parts import PART_NAMES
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
heading = 90 if "--crosswind" in sys.argv else 45 if "--quartering" in sys.argv else 0
angle_rad = np.radians(heading)
cross_axis = x * np.cos(angle_rad) + y * np.sin(angle_rad)
along_axis = -x * np.sin(angle_rad) + y * np.cos(angle_rad)
for side in (-1, 1):
    ridge = (
        (side * cross_axis >= 77.5) & (side * cross_axis <= 102.5) & (z >= 0) & (z < 7)
    )
    mask[np.broadcast_to(ridge, mask.shape)] = 1
printed = np.zeros_like(mask, dtype=bool)
stls = []
shield = next(
    (
        option
        for option in (
            "--shield6",
            "--shield12",
            "--side-open",
            "--baffle",
            "--canopy",
            "--swept",
            "--swept-short",
            "--wind-ring",
            "--guard-flare",
        )
        if option in sys.argv
    ),
    None,
)
extension = {
    "--shield6": 6.0,
    "--shield12": 12.0,
    "--side-open": 10.0,
    "--baffle": 24.0,
    "--canopy": 24.0,
}.get(shield, 0.0)
# The compact prototype is authored in FreeCAD. Historical trials still start
# from W because they replace different parts of that revision's geometry.
native_compact = (
    shield is None
    and {"--smooth-channel", "--full-round-lid"} <= set(sys.argv)
    and not {"--flared-lid", "--round-lid"} & set(sys.argv)
)
assembly = "../design/Vent.FCStd" if native_compact else "../revision-W/Vent-W.FCStd"
trial_doc = next(
    (arg.split("=", 1)[1] for arg in sys.argv if arg.startswith("--assembly=")), None
)
if trial_doc and not native_compact:
    sys.exit("--assembly requires the compact prototype flags")
doc = App.openDocument(str(Path(trial_doc or assembly).resolve()))
finished = {
    "Lid": ("FinishedLid", "Full-Round-Lid.step"),
    "Curb": ("FinishedCurb", "Smooth-Curb.step"),
}
for name in PART_NAMES:
    stl = out / (name + ".stl")
    source = name
    if native_compact and name in finished:
        source, _ = finished[name]
        if name == "Curb" and doc.getObject("RainCurb"):
            source = "RainCurb"
    shape = doc.getObject(source).Shape
    if native_compact and name in finished:
        _, filename = finished[name]
        shape.exportStep(str(out / filename))
    elif name == "Curb" and ({"--channel", "--smooth-channel"} & set(sys.argv)):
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
    elif name == "Lid" and (
        shield or {"--round-lid", "--full-round-lid", "--flared-lid"} & set(sys.argv)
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

        flare = "--flared-lid" in sys.argv or shield == "--guard-flare"
        if "--full-round-lid" in sys.argv or flare or shield:
            # Quarter circles tangent to both the top and the vertical skirt.
            join = 70.0

            angle = math.radians(18) if flare else 0.0

            def quarter(radius, top, start_angle, offset):
                return [
                    v(
                        71 + offset + radius * math.cos(t),
                        top - radius + radius * math.sin(t),
                    )
                    for t in (start_angle, (start_angle + math.pi / 2) / 2, math.pi / 2)
                ]

            outer, inner = (
                quarter(14.4, 30.0, angle, extension),
                quarter(11.6, 27.5, angle, extension),
            )
            if shield == "--side-open":
                outer, inner = (
                    quarter(9.4, 30.0, 0.0, extension + 5.0),
                    quarter(6.6, 27.5, 0.0, extension + 5.0),
                )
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
        if shield:
            # Larger circumference permits a lower circular drip edge above the ridges.
            a, b = v(85.4 + extension, 11.9), v(82.6 + extension, 11.9)
            bottom = v(84 + extension, 10.5)
            filename = "Shield-Lid.step"
            if shield == "--side-open":
                a, b = v(85.4 + extension, 3.4), v(82.6 + extension, 3.4)
                bottom = v(84 + extension, 2.0)
                filename = "Side-opening-Lid.step"
        if shield in ("--baffle", "--canopy"):
            a, b = v(85.4 + extension, 14.4), v(82.6 + extension, 14.4)
            bottom = v(84 + extension, 13.0)
            filename = "Baffled-Lid.step" if shield == "--baffle" else "Canopy-Lid.step"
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
        if shield in ("--swept", "--swept-short"):
            # Low-angle crown ending in a small rounded drip. The last crown
            # segment follows the windward ramp all the way to the rim.
            radius = 99 if shield == "--swept" else 90
            end_r = radius - 1.35

            def ramp(start_z, end_z, join, end_r):
                curve = Part.BezierCurve()
                curve.setPoles(
                    [
                        v(join, start_z),
                        v(join + 8, start_z),
                        v(end_r - 5, end_z + 3),
                        v(end_r, end_z),
                    ]
                )
                return curve.toShape()

            top = ramp(30, 14.4, join, end_r)
            lower = ramp(27.5, 11.9, join, end_r)
            lower.reverse()
            section = Part.Wire(
                [
                    top,
                    Part.Arc(
                        v(end_r, 14.4), v(radius, 13.15), v(end_r, 11.9)
                    ).toShape(),
                    lower,
                    Part.makeLine(v(join, 27.5), v(join, 30)),
                ]
            )
            filename = "Swept-Lid.step"
        ring = Part.Face(section).revolve(V(), V(0, 0, 1), 360)
        shape = (
            shape.common(Part.makeCylinder(join, 60, V(0, 0, -20)))
            .fuse(ring)
            .removeSplitter()
        )
        if shield == "--baffle":
            # A continuous second drip interrupts the underside water film.
            # The tapered root prints from the inverted lid with no free bridge.
            points = [v(82.5, 27.6), v(86, 24.5), v(87, 14.4)]
            edges = [Part.makeLine(a, b) for a, b in itertools.pairwise(points)]
            edges.append(Part.Arc(points[-1], v(88, 13.4), v(89, 14.4)).toShape())
            points = [v(89, 14.4), v(90, 24.5), v(93.5, 27.6), v(82.5, 27.6)]
            edges.extend(Part.makeLine(a, b) for a, b in itertools.pairwise(points))
            baffle = Part.Face(Part.Wire(edges)).revolve(V(), V(0, 0, 1), 360)
            shape = shape.fuse(baffle).removeSplitter()
        if shield == "--side-open":
            # Cut a parabola across the lower skirt: two sheltered ends and two
            # taller side openings. Reverse mounting gives the same geometry.
            span = 110.0
            peak = 6.0 + 13.5 * (span / (84.0 + extension)) ** 2
            edge = Part.BezierCurve()
            edge.setPoles(
                [V(-span, -110, peak), V(0, -110, 12.0 - peak), V(span, -110, peak)]
            )
            corners = [
                V(span, -110, peak),
                V(span, -110, -10),
                V(-span, -110, -10),
                V(-span, -110, peak),
            ]
            section = Part.Wire(
                [
                    edge.toShape(),
                    *[Part.makeLine(a, b) for a, b in itertools.pairwise(corners)],
                ]
            )
            shape = shape.cut(Part.Face(section).extrude(V(0, 220, 0))).removeSplitter()
            rim = [
                e
                for e in shape.Edges
                if e.Length > 200 and e.BoundBox.ZMin < 6.1 and e.BoundBox.ZMax > 18.0
            ]
            assert len(rim) == 2, [(e.Length, e.BoundBox) for e in rim]
            shape = shape.makeFillet(0.8, rim)
        if shield in ("--wind-ring", "--guard-flare"):
            # External ring sends incident wind up before it reaches the inlet.
            # Eight narrow bridges connect the crown to the annular wind guard.
            profile = [
                v(109, 10.6),
                v(112, 10.6),
                v(103.5, 25),
                v(100.5, 25),
                v(109, 10.6),
            ]
            guard = Part.Face(Part.makePolygon(profile)).revolve(V(), V(0, 0, 1), 360)
            bridge_profile = [
                v(82, 19.3),
                v(103.8, 21.4),
                v(103.4, 24.4),
                v(82, 22.3),
                v(82, 19.3),
            ]
            bridge = Part.Face(Part.makePolygon(bridge_profile)).extrude(V(0, 2.8, 0))
            bridge.translate(V(0, -1.4, 0))
            for k in range(8):
                spoke = bridge.copy()
                spoke.rotate(V(), V(0, 0, 1), k * 45)
                guard = guard.fuse(spoke)
            shape = shape.fuse(guard).removeSplitter()
            filename = (
                "Wind-Guard-Lid.step"
                if shield == "--wind-ring"
                else "Guarded-Flare-Lid.step"
            )
        assert shape.isValid() and len(shape.Solids) == 1
        shape.exportStep(str(out / filename))
    if heading:
        shape = shape.copy()
        shape.rotate(App.Vector(), App.Vector(0, 0, 1), heading)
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
    for theta in np.arange(count) * 2 * np.pi / count + angle_rad:
        mask[
            (np.hypot(x - rr * np.cos(theta), y - rr * np.sin(theta)) < 3)
            & (z >= lo)
            & (z <= hi)
        ] = 1
# Generic actuator annulus; no proprietary impeller geometry. Seal fan frame to mount.
frame = (np.maximum(abs(cross_axis), abs(along_axis)) <= 60) & (r >= 56)
mask[(frame | (r < 21)) & (z >= -38) & (z < -10.5)] = 1
disk = (z >= -26) & (z < -26 + dx)
mask[(r >= 21) & (r < 56) & disk & (mask == 0)] = 2
if "--surface" in sys.argv:
    write_links(out, printed, mask, origin, dx, stls)
mask.tofile(out / "mask.bin")
(out / "grid.json").write_text(
    json.dumps(
        {
            "nx": nx,
            "ny": ny,
            "nz": nz,
            "origin": origin,
            "dx": dx,
            "heading_deg": heading,
        }
    )
)
print(nx, ny, nz, "solid fraction", np.mean(mask == 1), "disk cells", np.sum(mask == 2))
