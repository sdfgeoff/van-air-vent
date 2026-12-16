"""Check CAD passage areas with the roof ridges in their installed positions."""

import sys
from math import cos, pi, sin
from pathlib import Path

import FreeCAD as App
import Part

V = App.Vector
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs/guard-flare")
doc = App.openDocument(str(Path("../revision-W/Vent-W.FCStd").resolve()))
lid = Part.read(str(next(folder.glob("*Lid.step"))))
curb = Part.read(str(folder / "Smooth-Curb.step"))
parts = [lid, curb] + [
    doc.getObject(name).Shape
    for name in ("UpperRing", "FairingTip", "InternalMount", "ScreenGuard")
]
ridges = [Part.makeBox(25, 240, 7, V(x, -120, 0)) for x in (-102.5, 77.5)]
assert len(lid.Solids) == 1 and lid.isValid() and curb.isValid()
assert lid.common(curb).Volume < 0.003
for k in range(8):
    x, y = 62.5 * cos(k * pi / 4), 62.5 * sin(k * pi / 4)
    outer = Part.makeCylinder(4.5, 5.1, V(x, y, 1.55))
    sleeve = outer.cut(Part.makeCylinder(2.86, 5.1, V(x, y, 1.55)))
    cap = Part.makeCylinder(2.85, 1.5, V(x, y, 6.71))
    assert sleeve.cut(curb).Volume < 0.002 and cap.cut(curb).Volume < 0.002
print(
    "Minimum clearance to a roof ridge (mm)", min(lid.distToShape(r)[0] for r in ridges)
)


# Include the fastener material inside the CAD screw holes.
screws = []
for radius, count, z, length in [
    (62.5, 8, -10.7, 16),
    (42.5, 4, 2.55, 16),
    (0, 1, 2.55, 16),
]:
    for k in range(count):
        x, y = radius * cos(k * 2 * pi / count), radius * sin(k * 2 * pi / count)
        screw = Part.makeCone(4, 2, 2, V(x, y, z)).fuse(
            Part.makeCylinder(2, length - 2, V(x, y, z + 2))
        )
        screws.append(screw)


def area(a, b):
    # Both mirror planes of the assembly coincide with the quarter-sector boundaries.
    line = Part.makeLine(V(a[0], 0, a[1]), V(b[0], 0, b[1]))
    face = line.revolve(V(), V(0, 0, 1), 90)
    for shape in parts + ridges:
        face = face.cut(shape)
    return (face.Area - sum(face.common(screw).Area for screw in screws)) * 0.04


def report(name, values):
    print(f"{name}: {min(values):.2f} cm2")


report("Guard", [area((0, -40.1), (56, -40.1))])
report(
    "Fan swept annulus, assumed diameter 112 and hub 42", [pi * (56**2 - 21**2) / 100]
)
report(
    "Axial passage",
    [
        area((0, z), (r, z))
        for z, r in [
            (-10, 57.5),
            (-6, 56),
            (-1, 56),
            (2, 50),
            (4, 50),
            (6, 50),
            (7.5, 50),
        ]
    ],
)
report(
    "Mesh net", [area((0, z), (66.7, z)) * (0.7 / 0.85) ** 2 for z in (14.249, 14.551)]
)
report(
    "Crest oblique",
    [
        area((r, z), (r + d, 27.5))
        for r, z in (
            (66.7, 15.35),
            (68.25, 15.61),
            (69.8, 15.87),
            (70.65, 15.87),
            (70.95, 15.87),
            (72, 15.87),
        )
        for d in (-3, -1, 0, 1, 3, 6)
    ],
)


def underside(r):
    ray = Part.makeLine(
        V(r * cos(pi / 8), r * sin(pi / 8), 0), V(r * cos(pi / 8), r * sin(pi / 8), 40)
    )
    return lid.common(ray).BoundBox.ZMin


rims = {
    "lid-full": 84.0,
    "shoulder": 84.0,
    "lip": 84.0,
    "inset": 84.0,
    "high": 84.0,
    "twin": 87.0,
    "filled": 87.0,
    "lid-flare": 85.4,
    "side": 94.0,
    "shield6": 90.0,
    "shield12": 96.0,
    "baffle": 108.0,
    "canopy": 108.0,
    "swept-short": 88.65,
    "swept": 97.65,
    "wind-ring": 84.0,
    "guard-flare": 85.4,
}
name = folder.name.removesuffix("-coarse").removesuffix("-intake")
rim = 84.0 if folder.parent.name == "open-study" else rims[name]
for r in (48.1, 50.1, 54, 60, 65, 68, 70, 71.5, 72.2, 74, 76, 78, 80, 82):
    ray = Part.makeLine(
        V(r * cos(pi / 8), r * sin(pi / 8), 0), V(r * cos(pi / 8), r * sin(pi / 8), 40)
    )
    land = curb.common(ray)
    floor = land.BoundBox.ZMax if land.Edges else 0
    report(f"Radial r={r}", [area((r, floor), (r, underside(r)))])
report(
    "Shoulder diagonals",
    [
        area((r, 15.87), (end, underside(end)))
        for r in (70, 71, 72)
        for end in (76, 78, 80, 82)
    ],
)
report(
    "Turn annulus",
    [area((71.9, z), (rim, z)) for z in (11.51, 12.9, 14.5, 15.3, 15.85)],
)
if name == "side":
    report(
        "Outlet curtain including ridges",
        [area((r, 0), (r, 20.5)) for r in (92.65, 93, 93.5, 94, 94.5, 95, 95.35)],
    )
else:
    report("Outlet curtain including ridges", [area((rim, 0), (rim, underside(rim)))])
if name == "baffle" and folder.parent.name != "open-study":
    report("Intermediate drip", [area((88, 0), (88, underside(88)))])
if name in ("wind-ring", "guard-flare"):
    # Upper branch only. Extra air can pass below the deflector as well.
    report(
        "Upper ring opening",
        [area((87.1, z), (100.4, z)) for z in (14.5, 18, 21, 23.5, 24.9)],
    )
    report(
        "Flare outlet sweep",
        [
            area((r, 0), (r, underside(r)))
            for r in (84.5, 84.8, 85.1, 85.4, 85.7, 86.0, 86.25)
            if name == "guard-flare"
        ]
        or [area((84, 0), (84, underside(84)))],
    )

if name in ("lip", "inset", "high"):
    # Check the oblique annular gap between the added sill and the rolled lid.
    report(
        "Splash lip to lid",
        [
            area(
                (
                    r - (1.6 if name in ("inset", "high") else 0),
                    z + (2.4 if name == "high" else 0),
                ),
                (end, underside(end)),
            )
            for r, z in ((71.6, 7.55), (72.75, 8.7), (73.56, 8.36), (73.9, 7.55))
            for end in (82.65, 82.9, 83.2, 83.6, 84.0)
        ],
    )

if name in ("twin", "filled"):
    report(
        "Splash lip to lid",
        [
            area((r + 1.35, z + 6.3), (end, underside(end)))
            for r, z in ((71.6, 7.55), (72.75, 8.7), (73.56, 8.36), (73.9, 7.55))
            for end in (85.65, 85.9, 86.2, 86.6, 87.0)
        ],
    )
    report(
        "Over splash lip",
        [
            area((r, 15.0), (r + d, underside(r + d)))
            for r in (74.1,)
            for d in (-2, -1, 0, 1, 2)
        ],
    )

if folder.parent.name == "open-study":
    report(
        "Crest to lid including baffle",
        [
            area((r, 15.87), (end, underside(end)))
            for r in (70.7, 71.3, 71.9, 72.1)
            for end in (74, 76, 77.8, 78.3, 78.6, 79, 80)
        ],
    )

if folder.name.startswith("native-"):
    extension = float(folder.name.split("-")[1])
    report(
        "Extended crest to rounded lid",
        [
            area(
                (r, curb.common(Part.makeLine(V(r, 0, 0), V(r, 0, 20))).BoundBox.ZMax),
                (end, underside(end)),
            )
            for r in (72 + extension, 72.10 + extension, 72.17 + extension)
            for end in (75, 77, 78, 79, 80, 81, 82, 82.7, 83.0)
        ],
    )
