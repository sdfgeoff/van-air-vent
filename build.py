"""Build a flat-roof prototype in mm with FreeCAD 1.x. Run from this directory."""
from pathlib import Path
from itertools import combinations
from math import pi, cos, sin
import FreeCAD as App, Part, Mesh, MeshPart
V = App.Vector
# Measure these at the actual mounting location; no air gap or compressible lining.
roof_stack = 1.0
bedding = 1.5
if not 0.5 <= roof_stack <= 6 or not 0 < bedding < 3:
    raise ValueError("Prototype supports a flat 0.5–6 mm rigid stack and <3 mm compressed bedding")
under = -roof_stack - bedding      # tray underside = 0
seat = under - 37                 # cabin fan mating face
fan_top = seat
fan_bottom = fan_top - 27
screen_bottom = fan_bottom - 3
doc = App.newDocument("RoofVent")
parts = {}
for folder in ('print','visual'):
    Path(folder).mkdir(exist_ok=True)
def cyl(r,z,h,x=0,y=0): return Part.makeCylinder(r,h,V(x,y,z))
def ring(ro,ri,z,h): return cyl(ro,z,h).cut(cyl(ri,z-1,h+2))
def revolve(points):
    p = [V(r,0,z) for r,z in points]
    return Part.Face(Part.makePolygon(p+[p[0]])).revolve(V(),V(0,0,1),360)
def circle(r,n,offset=0): return [(r*cos(offset+2*pi*i/n),r*sin(offset+2*pi*i/n)) for i in range(n)]
def bore(shape,points,r,z,h):
    return shape.cut(Part.makeCompound([cyl(r,z,h,x,y) for x,y in points]))
def add(name,shape,flip=False):
    shape=shape.removeSplitter()
    assert shape.isValid() and len(shape.Solids)==1, name
    parts[name]=shape
    obj=doc.addObject("PartDesign::Feature",name);obj.Label=name;obj.Shape=shape
    print_shape=shape.copy()
    if flip: print_shape.rotate(V(),V(1,0,0),180)
    print_shape.translate(V(0,0,-print_shape.BoundBox.ZMin))
    mesh=MeshPart.meshFromShape(Shape=print_shape,LinearDeflection=.09,AngularDeflection=.13,Relative=False)
    assert mesh.isSolid() and mesh.BoundBox.XLength<=300 and mesh.BoundBox.YLength<=300,name
    mesh.write('print/'+name+'.stl')
    visual(name,shape)
def visual(name,shape):
    m=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.23,AngularDeflection=.24,Relative=False)
    m.write('visual/'+name+'.stl')
roof_holes=circle(106,8,pi/8)
cap_holes=circle(129,4,pi/4)
closure_holes=circle(112,4,pi/4)
fan_holes=[(x,y) for x in (-62.25,62.25) for y in (-62.25,62.25)]
# Continuous sloped wet tray. Blind insert sockets in posts cannot communicate with roof.
tray=revolve([(90,0),(139,0),(139,2.7),(93,5.0),(93,11.8),(90,11.8)])
for x,y in cap_holes: tray=tray.fuse(cyl(6.3,2,17,x,y))
tray=bore(tray,cap_holes,2.05,12.9,7) # M3 short heat inserts
tray=bore(tray,roof_holes,6.2,3.85,3)  # level seats for bonded sealing washers
add('RainTray',bore(tray,roof_holes,2.8,-1,8))
# The flat exterior face serves as print bed. 90-degree countersink seats flush fasteners.
cap=cyl(148,19,3).fuse(ring(148,145,9,10)).fuse(ring(119,116.5,9.2,9.8))
for angle in (0,45,90,135):
    rib=Part.makeBox(280,2.8,3,V(-140,-1.4,16))
    rib.rotate(V(),V(0,0,1),angle)
    cap=cap.fuse(bore(rib,cap_holes,6.7,15,5))
cap=cap.fuse(ring(55,52,16,3))
cap=bore(cap,cap_holes,1.7,18,5)
for x,y in cap_holes: cap=cap.cut(Part.makeCone(1.7,3.3,1.6,V(x,y,20.4)))
add('DripCap',cap,True)
# Cabin reducer also forms the roof clamp. Fan insert and closure insert holes face down.
duct=revolve([(90,under),(116,under),(116,under-5),(94,under-5),(71,seat+7),
 (117,seat+7),(117,seat),(67,seat),(67,seat+5),(88,under-5),(90,under-4)])
duct=bore(duct,roof_holes,2.8,under-6,8)
duct=bore(duct,fan_holes+closure_holes,2.8,seat-1,6.7)
duct=bore(duct,[(87,0)],7.5,seat-1,9) # split grommet or sealed feed-through
add('CabinReducer',duct)
# Two-piece 0.3 mm mesh clamp with central finger guard. Four bolts clamp fan too.
z=screen_bottom
screen=ring(69,65,z,3)
for x,y in fan_holes:
    disk=cyl(6,z,3,x,y)
    bx=Part.makeBox(26,10,3,V(64,-5,z))
    import math
    bx.rotate(V(),V(0,0,1),math.degrees(math.atan2(y,x)))
    screen=screen.fuse(bx).fuse(disk)
for r in (15,28,41,54):screen=screen.fuse(ring(r+1.1,r-1.1,z,2))
for deg in (0,60,120):
    bar=Part.makeBox(132,2.5,2,V(-66,-1.25,z));bar.rotate(V(),V(0,0,1),deg)
    screen=screen.fuse(bar)
screen=screen.cut(cyl(68,fan_bottom-.45,.46))
add('ScreenGuard',bore(screen,fan_holes,2.25,z-1,5))
# Blind removable cup independently screws to reducer outside fan & cable feed.
rim=seat-1                       # 1 mm compressed closed cell gasket
floor=screen_bottom-9
cup=ring(108,103,floor,rim-floor).fuse(cyl(108,floor-3,3))
for x,y in closure_holes:cup=cup.fuse(cyl(6,rim-3,3,x,y))
add('StormCup',bore(cup,closure_holes,2.25,rim-4,6))
# Check assembled print-to-print clashes, including the optional cup.
for (a,sa),(b,sb) in combinations(parts.items(),2):
    assert sa.common(sb).Volume<.01,(a,b)
doc.recompute()
doc.saveAs(str(Path('RoofVent.FCStd').resolve()))
Part.export(doc.Objects,'RoofVent.step')
# Optional manufacturer reference held outside print files. Reverse axial orientation
# so the discharge/strut face of the fan is nearest the roof.
sources=list(Path('reference').glob('*.stp'))
if sources:
    fan=Part.read(str(sources[0])).copy()
    fan.rotate(V(),V(1,0,0),180)
    # CAD rotor is highest at z=24.69, struts and label at z~0.
    fan.translate(V(0,0,fan_top-1))
    visual('Fan',fan)
# Illustrations below show hardware and consumables schematically.
visual('Roof',Part.makeBox(330,320,roof_stack,V(-165,-160,under)).cut(cyl(90,under-1,roof_stack+2)).cut(Part.makeCompound([cyl(2.8,under-1,roof_stack+2,x,y) for x,y in roof_holes])))
visual('Bedding',bore(ring(113,91,-bedding,bedding),roof_holes,2.8,-bedding-1,bedding+2))
visual('MeshDisc',cyl(67.7,fan_bottom-.45,.3))
visual('CupSeal',ring(107.8,103.2,rim,1))
def hardware(name,points,r,z,l,head,above=True):
    objs=[]
    for x,y in points:
        sh=cyl(r,z,l,x,y)
        sh=sh.fuse(cyl(head,z+l if above else z-1.9,1.9,x,y))
        objs.append(sh)
    visual(name,Part.makeCompound(objs))
hardware('RoofBolts',roof_holes,2.45,under-10,13.85-under,4.2)
hardware('FanBolts',fan_holes,1.95,screen_bottom,35,3.5,False)
hardware('CapBolts',cap_holes,1.45,14,6,2.9)
hardware('CupBolts',closure_holes,1.95,rim-3,8,3.4,False)
for name in ('RainTray','DripCap','CabinReducer','ScreenGuard'):
    slab=Part.makeBox(340,170,200,V(-170,0,-120))
    visual('Section'+name,parts[name].common(slab))
nutparts=[]
for x,y in roof_holes:
    nutparts.append(ring(5,2.65,under-6,1).translated(V(x,y,0)))
    nutparts.append(ring(4.6,2.45,under-10,4).translated(V(x,y,0)))
visual('RoofNuts',Part.makeCompound(nutparts))
print('Five closed single-solid print meshes; all ten assembled print-pair checks passed.')
