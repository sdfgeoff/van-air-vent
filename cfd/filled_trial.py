"""Build a trial curb with the same outer crest, closed slots and a draining top."""
from pathlib import Path
import sys

import FreeCAD as App
import Part

doc = App.openDocument(str(Path("../design/Vent.FCStd").resolve()))
axis = App.Vector(0, 0, 1)
origin = App.Vector()
profile = doc.WeatherProfile.Shape.Wires[0]
rim = Part.Face(profile).revolve(origin, axis, 360)
# Start outside the removable mesh ring (R70.65). The fill meets the
# original lip at R74.1 / Z15, where its rounded outer face begins.
rz = [(70.7, 3), (73, 3), (74.1, 13.5), (74.1, 15), (71.8, 15.87), (70.7, 15.87)]
points = [App.Vector(r, 0, z) for r, z in rz]
fill = Part.Face(Part.makePolygon(points + points[:1])).revolve(origin, axis, 360)
curb = doc.FinishedCurb.Shape.multiFuse([rim, fill]).removeSplitter()
assert curb.isValid() and len(curb.Solids) == 1
assert curb.common(doc.UpperRing.Shape).Volume < 0.001
# geometry.py reads the finished RainCurb feature by name.
doc.RainCurb.Tool = doc.addObject("Part::Feature", "ContinuousShoulder")
doc.ContinuousShoulder.Shape = rim.fuse(fill).removeSplitter()
doc.recompute()
assert abs(doc.RainCurb.Shape.Volume - curb.Volume) < 0.01
doc.saveAs(str(Path(sys.argv[1]).resolve()))
