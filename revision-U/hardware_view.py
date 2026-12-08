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
sets={'RoofScrews':arr(62.5,8,-10.7,16),'LidScrews':arr(42.5,4,2.55,16),
      'CentreScrew':[screw(0,0,2.55,16)],'FanScrews':[screw(x,y,-42,35) for x in [-52.5,52.5] for y in [-52.5,52.5]]}
for name,shapes in sets.items(): mesh(name,Part.makeCompound(shapes))
