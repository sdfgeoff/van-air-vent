"""Export installed geometry and bed-oriented copies of the six printed parts."""

import argparse
import json
from pathlib import Path

import FreeCAD as App
import MeshPart

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument(
    "--assembly", type=Path, default=Path(__file__).with_name("Vent.FCStd")
)
args = parser.parse_args()
doc = App.openDocument(str(args.assembly.resolve()))
doc.recompute()
installed = args.output / "installed"
print_dir = args.output / "print"
for directory in (installed, print_dir):
    directory.mkdir(parents=True, exist_ok=True)
names = []
for name, source in (
    ("Curb", "FinishedCurb"),
    ("Lid", "FinishedLid"),
    ("UpperRing", "UpperRing"),
    ("FairingTip", "FairingTip"),
    ("InternalMount", "InternalMount"),
    ("ScreenGuard", "ScreenGuard"),
):
    shape = doc.getObject(source).Shape
    assert len(shape.Solids) == 1 and shape.isValid(), source
    for directory in (installed, print_dir):
        part = shape.copy()
        if directory == print_dir:
            if name in ("Lid", "FairingTip"):
                part.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
            part.translate(App.Vector(0, 0, -part.BoundBox.ZMin))
        mesh = MeshPart.meshFromShape(
            Shape=part, LinearDeflection=0.08, AngularDeflection=0.14
        )
        assert mesh.isSolid(), name
        mesh.write(str(directory / (name + ".stl")))
    shape.exportStep(str(installed / (name + ".step")))
    names.append(name + ".stl")
(installed / "meshes.json").write_text(
    json.dumps({"units": "mm", "parts": names}, indent=2) + "\n"
)
