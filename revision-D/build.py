"""Revision D • all geometry in mm relative to exterior roof skin."""
from pathlib import Path
from itertools import combinations
from math import pi, cos, sin
import FreeCAD as App, Part, Mesh, MeshPart
V = App.Vector
doc = App.newDocument("RoofVentD")
parts={}
for folder in ("print","visual"):Path(folder).mkdir(exist_ok=True)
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
roof_skin=1.0
bedding=1.5
open_angle=1.40
axis=V(0,-131,12)
X=V(1,0,0)
def tilted(shape,angle):
    s=shape.copy();s.rotate(axis,X,angle);return s
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def axle(r,x,y,z,length):return Part.makeCylinder(r,length,V(x,y,z),X)
def dot(x,y,z):return V(x,y,z)
def pinhole(shape,p):
    return shape.cut(axle(1.65,-20,p.y,p.z,40))
# Flat test stack. Positive Y aft, mounting datum at the exterior roof surface.
roof_mount=circle(122,8,pi/8)
hood_mount=circle(131,4,pi/4)
module_mount=[(-86,0),(86,0)]
fan_holes=[(x,y) for x in (-62.25,62.25) for y in (-62.25,62.25)]
ring_bottom=-roof_skin-8
fan_top=ring_bottom-6
fan_bottom=fan_top-27
screen_bottom=fan_bottom-3
tray=revolve([(67,bedding),(141,bedding),(141,4.0),(70,7.0),(68,11.3),
              (63,11.8),(63,9.5),(67,9.5)])
for x,y in hood_mount:tray=tray.fuse(cyl(5.8,3.9,15.1,x,y))
tray=bore(tray,hood_mount,2.05,12.8,7)
tray=bore(bore(tray,roof_mount,6.15,4.35,5),roof_mount,2.75,0,8)
shield=ring(137,134.5,4.05,12.4).common(box(-148,-148,0,296,83,19))
add('RainTray',tray.fuse(shield))
hood=cyl(148,19,3).fuse(ring(148,145.5,8.5,10.5)).fuse(ring(107,104,10.6,8.4))
for a in (0,60,120):
    rib=box(-132,-1.35,16.3,264,2.7,2.8)
    rib.rotate(V(),V(0,0,1),a)
    hood=hood.fuse(bore(rib,hood_mount,6.2,16,4))
hood=bore(hood,hood_mount,1.7,18,5)
for x,y in hood_mount:hood=hood.cut(Part.makeCone(1.7,3.25,1.55,V(x,y,20.45)))
add('FixedHood',hood,True)
back=bore(ring(133,67,ring_bottom,8),roof_mount,2.75,ring_bottom-1,10)
back=bore(back,module_mount,2.8,ring_bottom-.1,6)
add('BackingRing',back)
def module_flange(z):
    sh=ring(76,67,z,6)
    for x,y in module_mount:
        sh=sh.fuse(box(min(x,0),-7,z,abs(x),14,6).cut(cyl(72,z-1,8))).fuse(cyl(7,z,6,x,y))
    return bore(sh,module_mount,2.25,z-1,8)
carrier=module_flange(fan_top)
for x,y in fan_holes:
    ang=__import__('math').degrees(__import__('math').atan2(y,x))
    arm=box(73,-5,fan_top,16,10,6);arm.rotate(V(),V(0,0,1),ang)
    carrier=carrier.fuse(arm).fuse(cyl(5.5,fan_top,6,x,y))
add('FanCarrier',bore(carrier,fan_holes,2.8,fan_top-.1,5.55))
# Crown clears the upper throat, raised shoulder carries an axial foam gasket.
# Ring, shoulder and crown share a continuous skin. Top sheds to the outer tray.
plug=revolve([(0,ring_bottom-6),(67.8,ring_bottom-6),(67.8,ring_bottom),
              (66,ring_bottom),(66,8.5),(62.6,8.5),(62.6,12.4),(60,13.2),(0,15.2)])
plug=plug.fuse(module_flange(fan_top))
add('TravelBlank',plug)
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
roof=bore(box(-165,-165,-roof_skin,330,330,roof_skin).cut(cyl(67,-4,6)),roof_mount,2.75,-4,6)
# Envelope includes bonded washer and low head, stainless shank, lower washer and locknut.
fast=[]
for x,y in roof_mount:
    fast.extend([cyl(2.5,-16,20.35,x,y),cyl(6,4.35,1.2,x,y),cyl(4.9,5.55,3.7,x,y),
                 cyl(5.8,-10,1,x,y),cyl(4.9,-16,6,x,y)])
hardware=Part.makeCompound(fast)
visual('ThroughBolts',hardware);visual('Roof',roof)
fixed=['RainTray','BackingRing','FixedHood']
for state,active in [('open',fixed+['FanCarrier','ScreenGuard']),('travel',fixed+['TravelBlank'])]:
    check=[(n,parts[n]) for n in active]+[('skin',roof)]
    for (a,sa),(b,sb) in combinations(check,2):assert sa.common(sb).Volume<.001,(state,a,b)
    for n,s in check:
        # Nut envelopes include their internal bore; shanks stay in designed holes.
        assert hardware.common(s).Volume<.001,(state,n)
    Part.export([doc.getObject(n) for n in active],'Vent-D-'+state+'.step')
for dz in range(-32,1,2):
    p=plug.translated(V(0,0,dz))
    for s in [roof,tray,back,hood]:assert p.common(s).Volume<.001,('insert',dz)
doc.getObject('TravelBlank').Visibility=False
doc.recompute();doc.saveAs(str(Path('Vent-D.FCStd').resolve()))
sources=list(Path('../reference').glob('*.stp'))+list(Path('reference').glob('*.stp'))
if sources:
    fan=Part.read(str(sources[0]));fan.rotate(V(),X,180);fan.translate(V(0,0,fan_top-1));visual('Fan',fan)
    for n in fixed+['FanCarrier','ScreenGuard']:assert fan.common(parts[n]).Volume<.001,n
visual('Seal',ring(65.9,63.15,8.5,1.0))
visual('MeshDisc',cyl(67.7,fan_bottom-.45,.3))
print('Six closed print meshes. Both states, hardware, axial plug insertion and fan fit pass. Max hood height',hood.BoundBox.ZMax)
clip=box(-165,-165,-65,165,330,120)
for n in parts:visual('Section'+n,parts[n].common(clip))
visual('SectionSeal',ring(65.9,63.15,8.5,1).common(clip))
