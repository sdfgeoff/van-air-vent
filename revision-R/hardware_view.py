from pathlib import Path
from math import sin,cos,pi
import FreeCAD as A,Part,MeshPart
V=A.Vector
def screw(x,y,z,l):
    return Part.makeCone(4,2,2,V(x,y,z)).fuse(Part.makeCylinder(2,l-2,V(x,y,z+2)))
def mesh(name,sh):
    m=MeshPart.meshFromShape(Shape=sh,LinearDeflection=.09,AngularDeflection=.15,Relative=False)
    m.write('visual/'+name+'.stl')
def arr(r,n,z,l):
    return [screw(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z,l) for i in range(n)]
sets={'RoofScrews':arr(62.5,8,-10.7,16),'LidScrews':arr(42.5,4,5.32,16),
      'FanScrews':[screw(x,y,-42,35) for x in [-52.5,52.5] for y in [-52.5,52.5]],
      'CentreScrew':[screw(0,0,4.12,16)]}
seats=[]
for x in [-52.5,52.5]:
    for y in [-52.5,52.5]:
        seats.append(Part.makeCylinder(5.75,2.5,V(x,y,-42)).cut(Part.makeCylinder(2.25,2.5,V(x,y,-42))).cut(Part.makeCone(4,2.25,1.75,V(x,y,-42))))
sets['FanSeats']=seats
for name,shapes in sets.items():mesh(name,Part.makeCompound(shapes))
