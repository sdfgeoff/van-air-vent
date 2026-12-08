import FreeCAD as A, Part
from math import cos,sin,tau
d=A.openDocument('Vent-Q.FCStd')
parts=[d.getObject(s).Shape for s in ('Curb','InternalMount','Lid','FairingTip')]
# Measure vertical cylinder windows across the radial air path. Get the
# section height between feet, then subtract all seats inside the 45 degree sector.
from math import pi,acos
for r in [51.01,52.5,53.69,56,60,62.5,66,69.85,77,82,87,88.6,89.8]:
    x,y=r*cos(pi/8),r*sin(pi/8)
    line=Part.makeLine(A.Vector(x,y,0),A.Vector(x,y,40))
    ceiling=line.common(parts[2]).BoundBox.ZMin
    wet=line.common(parts[0])
    floor=wet.BoundBox.ZMax if wet.Edges else 0.
    f=Part.makeCylinder(r,ceiling-floor,A.Vector(0,0,floor),A.Vector(0,0,1),45).Faces[0]
    for p in parts:f=f.cut(p)
    area=8*f.Area
    # Conservative shoulders: full 7 mm high wherever |x| >= 77.5.
    if r>77.5: area-=4*r*acos(77.5/r)*7
    print('radial',r,round(area/100,1),'cm2')
for z,r in [(-6.99,60),(-1,50),(3.51,48),(10.39,48),(13.4,51)]:
    f=Part.Face(Part.Wire([Part.makeCircle(r,A.Vector(0,0,z))]))
    for p in parts:f=f.cut(p)
    print('axial',z,round(f.Area/100,1),'cm2')
for side in (-1,1):
    roof_ridge=Part.makeBox(20,200,7,A.Vector(77.5 if side==1 else -97.5,-100,0))
    print('ridge clearance',round(roof_ridge.distToShape(parts[2])[0],2),'mm')
for i in range(8):
 x,y=62.5*cos(tau*i/8),62.5*sin(tau*i/8)
 for n,z,h,r in [(0,1.51,5.18,2.849),(0,8.11,5.53,2.849),(1,-11,10,2),(2,13.66,15.4,2.0)]:
  assert parts[n].common(Part.makeCylinder(r,h,A.Vector(x,y,z))).Volume<.001
for n,z,h,r in [(3,-7,20.4,2.0),(2,13.65,5.48,2.849)]:
 assert parts[n].common(Part.makeCylinder(r,h,A.Vector(0,0,z))).Volume<.001
print('Fastener paths checked')
# Check purchased screws against every printed component and each other.
V=A.Vector
def flat(x,y,z,sign,length):
    axis=V(0,0,sign)
    return Part.makeCone(4,2,2,V(x,y,z),axis).fuse(Part.makeCylinder(2,length-2,V(x,y,z+sign*2),axis))
bolts=[flat(0,0,1.5,1,16)]
for i in range(8):
    x,y=62.5*cos(tau*i/8),62.5*sin(tau*i/8)
    bolts.extend([flat(x,y,-10.7,1,16),flat(x,y,24.9,-1,16)])
for x in [-62.25,62.25]:
    for y in [-62.25,62.25]:
        bolts.append(flat(x,y,-42,1,35))
        seat=Part.makeCylinder(5.75,2.5,V(x,y,-42)).cut(Part.makeCylinder(2.25,2.5,V(x,y,-42))).cut(Part.makeCone(4,2.25,1.75,V(x,y,-42)))
        assert bolts[-1].common(seat).Volume<.002
for i,b in enumerate(bolts):
    for p in parts+bolts[:i]: assert b.common(p).Volume<.002
print('21 M4 screw envelopes clear printed housing and each other.')
from pathlib import Path
fan=Part.read(str(next(Path('../reference').glob('*.stp'))))
for angle,offset in [(0,-37),(180,-12)]:
    placed=fan.copy()
    placed.rotate(V(),V(1,0,0),angle)
    placed.translate(V(0,0,offset))
    for i,bolt in enumerate(bolts):
        assert placed.common(bolt).Volume<.002, (angle,i)
print('All screw envelopes clear the fan CAD in both orientations.')
