"""Author the rain channel and upper lip in one native FreeCAD section."""

import sys
from math import cos, pi, sin
from pathlib import Path

import FreeCAD as A
import Part

V = A.Vector
root = Path("runs/open-study").resolve()
offset = float(sys.argv[1])
out = Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True, parents=True)
doc = A.openDocument(str(root / "Base.FCStd"))
original = doc.Curb.Shape.copy()
for name in ("FinishedCurb", "Channel", "ChannelProfile", "Curb"):
    doc.removeObject(name)

sketch = doc.addObject("Sketcher::SketchObject", "CurbProfile")
sketch.Label = "Curb section — bedding, lower channel and crest"
sketch.Placement = A.Placement(V(), A.Rotation(V(1, 0, 0), 90))
p = (52, 1.5)


def segment(*points, arc=False):
    global p
    pts = [V(*q, 0) for q in (p, *points)]
    if arc:
        geom = Part.Arc(*pts)
    elif len(pts) == 2:
        geom = Part.LineSegment(*pts)
    else:
        curve = Part.BezierCurve()
        curve.setPoles(pts)
        geom = curve.toBSpline()
    sketch.addGeometry(geom, False)
    p = points[-1]


segment((73, 1.5))
segment((73, 3.25))
segment((72.85, 3.60), (72.5, 3.75), arc=True)
segment((71.8, 4.2))
segment((70.4, 5.1), (66, 5.5), (66, 8.5))
segment((66, 10.5), (68, 10.5), (69, 10.5))
# A single continuous cubic runs from the lobe to the outside of the crest.
# The next segment shares its vertical tangent and finishes horizontally.
segment((71.15, 10.5), (72.18 + offset, 13.2), (72.18 + offset, 15.15))
segment((72.18 + offset, 15.57), (72.15 + offset, 15.87), (72 + offset, 15.87))
segment((70.95, 15.87))
segment((70.95, 14.25))
segment((66.7, 14.25))
segment((62, 12.3), (57, 8.3), (52, 7.8))
segment((52, 1.5))
rim = doc.addObject("Part::Revolution", "CurbRevolution")
rim.Source = sketch
rim.Axis = V(0, 0, 1)
rim.Angle = 360
rim.Solid = True
doc.recompute()


def feature(name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    return obj


# Reuse the existing lid fasteners and the eight lands around the M4 inserts.
core = original.common(Part.makeCylinder(60, 20))
lands = []
bores = []
for n in range(8):
    a = n * pi / 4
    x, y = 62.5 * cos(a), 62.5 * sin(a)
    lands.append(original.common(Part.makeCylinder(4.8, 8.6, V(x, y, 1.5))))
    bores.append(Part.makeCylinder(2.85, 5.3, V(x, y, 1.4)))
core = core.multiFuse(lands).removeSplitter()
assert len(core.Solids) == 1
mount = feature("MountingCore", core.Solids[0])
body = doc.addObject("Part::Fuse", "CurbWithMounts")
body.Base = rim
body.Tool = mount
body.Refine = True
finished = doc.addObject("Part::Cut", "FinishedCurb")
finished.Base = body
finished.Tool = feature("InsertBores", Part.makeCompound(bores))
finished.Refine = True
doc.recompute()
assert finished.Shape.isValid() and len(finished.Shape.Solids) == 1
for name in ("UpperRing", "FinishedLid"):
    assert finished.Shape.common(doc.getObject(name).Shape).Volume < 0.001
for obj in (sketch, rim, mount, body, finished.Tool):
    obj.Visibility = False
finished.Label = "Curb — integral rain channel"
doc.recompute()
doc.saveAs(str(out / "Trial.FCStd"))
finished.Shape.exportStep(str(out / "Curb.step"))
