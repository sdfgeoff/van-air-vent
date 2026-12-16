"""Create matched open-channel CAD experiments from the d17d806 assembly."""

import sys
from math import cos, pi, sin
from pathlib import Path

import FreeCAD as A
import Part

root = Path("runs/open-study").resolve()
variant = sys.argv[1]
doc = A.openDocument(str(root / "Base.FCStd"))
V = A.Vector


def revolve(segments):
    edges = []
    for coords in segments:
        pts = [V(r, 0, z) for r, z in coords]
        if len(pts) == 2:
            edges.append(Part.makeLine(*pts))
        else:
            curve = Part.BezierCurve()
            curve.setPoles(pts)
            edges.append(curve.toShape())
    return Part.Face(Part.Wire(edges)).revolve(V(), V(0, 0, 1), 360)


def feature(name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    return obj


if variant in ("low", "low-supported", "shallow"):
    # Preserve both end tangents where the cut rejoins the original curb.
    radius, height = (66, 8.5) if variant.startswith("low") else (68, 10)
    cutter = revolve(
        [
            [(71.8, 4.2), (70.4, 5.1), (radius, 5.5), (radius, height)],
            [
                (radius, height),
                (radius, height + 2),
                (69, height + 2),
                (69, height + 2),
            ],
            [(69, height + 2), (70.25, height + 2), (71.613, 13.01), (71.743, 13.8)],
            [(71.743, 13.8), (90, 13.8)],
            [(90, 13.8), (90, 4.2)],
            [(90, 4.2), (71.8, 4.2)],
        ]
    )
    if variant == "low-supported":
        for n in range(8):
            a = n * pi / 4
            # Preserve the native body around every roof-clamp insert.
            boss = Part.makeCylinder(4.8, 8.6, V(62.5 * cos(a), 62.5 * sin(a), 1.5))
            cutter = cutter.cut(boss)
    doc.FinishedCurb.Tool = feature("TrialChannel", cutter)
elif variant == "baffle":
    rib = revolve(
        [
            [(77, 26), (77.7, 23.9), (78.3, 22.5)],
            [(78.3, 22.5), (78.65, 21.8), (79.05, 22.45)],
            [(79.05, 22.45), (80.2, 24)],
            [(80.2, 24), (77, 26)],
        ]
    )
    doc.FinishedLid.Tool = feature(
        "CrownWithBaffle", doc.FinishedLid.Tool.Shape.fuse(rib).removeSplitter()
    )
elif variant == "rounded":
    cut = revolve(
        [
            [(71.4, 15.87), (72.08, 15.87), (72.15, 15.12)],
            [(72.15, 15.12), (74, 14.8)],
            [(74, 14.8), (74, 17)],
            [(74, 17), (71.4, 17)],
            [(71.4, 17), (71.4, 15.87)],
        ]
    )
    doc.FinishedCurb.Tool = feature(
        "RecessAndLipRound", doc.FinishedCurb.Tool.Shape.fuse(cut)
    )
elif variant != "baseline":
    raise ValueError(variant)
doc.recompute()
for obj in (doc.FinishedLid, doc.FinishedCurb):
    assert len(obj.Shape.Solids) == 1 and obj.Shape.isValid(), obj.Name
out = root / variant
out.mkdir(exist_ok=True)
doc.saveAs(str(out / "Trial.FCStd"))
