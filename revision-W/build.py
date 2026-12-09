"""Slim cabin parts for the revision V intake. Coordinates in assembly mm."""
from pathlib import Path
from itertools import product
from math import sin, cos, tau
import FreeCAD as A
import Part, MeshPart
V = A.Vector
doc = A.openDocument(str(Path('../revision-V/Vent-V.FCStd').resolve()))
def cylinder(r,z,h,x=0,y=0):
    return Part.makeCylinder(r,h,V(x,y,z))
def square(width, radius, z, height):
    s=Part.makeBox(width,width,height,V(-width/2,-width/2,z))
    return s.makeFillet(radius,[e for e in s.Edges if e.BoundBox.ZLength>height-.01])
mount=square(142,9,-11,8).fuse(cylinder(70,-3,2)).cut(Part.makeCone(57.5,50,10,V(0,0,-11)))
for i in range(8):
    x,y=62.5*cos(tau*i/8),62.5*sin(tau*i/8)
    mount=mount.cut(cylinder(2.25,-12,14,x,y)).cut(Part.makeCone(4.3,2.25,2.05,V(x,y,-11)))
guard=square(120,5,-42,4).cut(cylinder(56,-43,6))
bars=[]
for angle in (0,60,120):
    b=Part.makeBox(114,2.4,2.5,V(-57,-1.2,-42))
    b.rotate(V(),V(0,0,1),angle)
    bars.append(b)
for i in range(1,7):
    r=8*i
    bars.append(cylinder(r+.9,-42,2.5).cut(cylinder(r-.9,-43,5)))
guard=guard.fuse(bars[0].multiFuse(bars[1:]).common(cylinder(57,-42,2.5)))
for x,y in product((-52.5,52.5),repeat=2):
    mount=mount.cut(cylinder(2.85,-11.1,5.6,x,y))
    guard=guard.cut(cylinder(2.25,-43,6,x,y)).cut(Part.makeCone(4.3,2.25,2.05,V(x,y,-42)))
for name,shape in [('InternalMount',mount),('ScreenGuard',guard)]:
    shape=shape.removeSplitter()
    assert shape.isValid() and len(shape.Solids)==1
    doc.getObject(name).Shape=shape
    bed=shape.copy()
    bed.translate(V(0,0,-shape.BoundBox.ZMin))
    m=MeshPart.meshFromShape(Shape=bed,LinearDeflection=.09,AngularDeflection=.14,Relative=False)
    assert m.isSolid()
    m.write(name+'-W.stl')
def clear(a,b): assert a.common(b).Volume < .003
fan=Part.read(str(next(Path('../reference/120mm').glob('*.stp'))))
for angle,z in [(0,-37),(180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,z))
    for obj in doc.Objects: clear(obj.Shape,f)
    for x,y in product((-52.5,52.5),repeat=2):
        bolt=Part.makeCone(4,2,2,V(x,y,-42)).fuse(cylinder(2,-40,33,x,y))
        for part in (f,guard,mount):clear(part,bolt)
doc.recompute()
doc.saveAs(str(Path('Vent-W.FCStd').resolve()))
print('Validated both fan orientations, four screws and two closed print meshes.')
