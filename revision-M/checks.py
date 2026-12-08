import FreeCAD as A, Part
from math import cos,sin,tau
d=A.openDocument('Vent-M.FCStd')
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
 for n,z,h,r in [(0,1.51,5.18,2.849),(0,9.16,4.48,1.999),(1,-11,10,2),(2,13.66,15.4,1.6)]:
  assert parts[n].common(Part.makeCylinder(r,h,A.Vector(x,y,z))).Volume<.001
for n,z,h,r in [(3,-7,20.4,1.6),(2,13.65,4.48,1.999)]:
 assert parts[n].common(Part.makeCylinder(r,h,A.Vector(0,0,z))).Volume<.001
print('Fastener paths checked')
# Nominal screw envelopes, DIN-style 6 mm diameter 90-degree M3 heads.
# Socket head M4 has a 7 mm diameter head, 4 mm tall. Insert threads are idealised.
V=A.Vector
def socket(x,y,z,length):
    return Part.makeCylinder(3.5,4,V(x,y,z-4)).fuse(Part.makeCylinder(2,length,V(x,y,z)))
def countersunk(x,y,z,sign,length):
    axis=V(0,0,sign)
    return Part.makeCone(3,1.5,1.5,V(x,y,z),axis).fuse(Part.makeCylinder(1.5,length-1.5,V(x,y,z+sign*1.5),axis))
bolts=[countersunk(0,0,-6.7,1,25)]
for i in range(8):
    x,y=62.5*cos(tau*i/8),62.5*sin(tau*i/8)
    bolts.extend([socket(x,y,-6,12),countersunk(x,y,28.4,-1,18)])
for x in [-62.25,62.25]:
    for y in [-62.25,62.25]: bolts.append(socket(x,y,-42,35))
for b in bolts:
    for p in parts: assert b.common(p).Volume<.002
print('21 nominal screw envelopes clear printed housing.')
