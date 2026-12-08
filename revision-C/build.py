"""Revision C • all geometry in mm relative to exterior roof skin."""
from pathlib import Path
from itertools import combinations
from math import pi, cos, sin
import FreeCAD as App, Part, Mesh, MeshPart
V = App.Vector
doc = App.newDocument("RoofVentC")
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
# Roof datum z=0; all fastening passes inside the same 134 mm circular cut.
clamp_holes=circle(59,6)
carrier_holes=circle(98,4,pi/4)
offset=-20.0
fan_holes=[(x,y+offset) for x in (-62.25,62.25) for y in (-62.25,62.25)]
keeper_holes=[(-13,59),(13,59)]
fan_top=-15
fan_bottom=fan_top-27
screen_bottom=fan_bottom-3
tray=revolve([(67,bedding),(143,bedding),(143,4.2),(109,6.1),(109,13),(103,13),(103,6.7),(67,5.7)])
def lug(angle,z,h):
    ear=box(59,-7,z,12,14,h).fuse(cyl(7,z,h,59,0));ear.rotate(V(),V(0,0,1),angle);return ear
for i in range(6):tray=tray.fuse(lug(i*60,bedding,8))
tray=bore(tray,clamp_holes,2.8,bedding-.1,5.9)
# A front splash wall, between the downturned outer skirt and the inner baffle.
frontwall=ring(142,140,4,9).common(box(-150,-150,0,300,95,20))
tray=tray.fuse(frontwall.cut(axle(3.1,-155,-131,12,310)))
for x in (-26,15):
    tray=tray.fuse(box(x,-134,4,11,6,8)).fuse(axle(5,x,-131,12,11))
tray=tray.cut(axle(2.12,-40,-131,12,80))
add('RainTray',tray)
# Independent backing ring clamps first; its ears are accessible before fitting carrier.
ring_bottom=-roof_skin-8
back=ring(106,67,ring_bottom,8)
for i in range(6):back=back.fuse(lug(i*60,ring_bottom,8))
back=bore(back,clamp_holes,2.25,ring_bottom-1,10)
back=bore(back,clamp_holes,4.35,ring_bottom-.1,3.1)  # recessed low heads
back=bore(back,carrier_holes,2.8,ring_bottom-.1,6)
add('BackingClamp',back)
# Shallow offset plenum and four external seats. Fan always remains below intact roof skin.
carrier=cyl(105,fan_top,4).cut(cyl(67,fan_top-1,6,0,offset))
carrier=carrier.fuse(ring(105,92,fan_top+3.9,ring_bottom-fan_top-3.9))
for x,y in fan_holes+keeper_holes:carrier=carrier.fuse(cyl(5,fan_top+3.9,2.0,x,y))
carrier=bore(carrier,fan_holes+keeper_holes,2.8,fan_top-.1,5.5)
carrier=carrier.cut(box(-4.8,53,fan_top-1,9.6,13,10))
carrier=bore(carrier,carrier_holes,2.25,fan_top-1,12)
for x,y in carrier_holes:carrier=carrier.cut(Part.makeCone(4.3,2.25,2.05,V(x,y,fan_top)))
add('OffsetFanCarrier',carrier)
# Keeper overlaps the rear edge of the fan only in height. Both cheeks remain outside frame.
keeper=box(-20,52,fan_top-4,40,15,4).cut(box(-4.8,51,-65,9.6,17,70))
keeper=keeper.fuse(box(-20,66.7,fan_top-4,40,3.5,4))
for x in (-10,5.2):keeper=keeper.fuse(box(x,53,-48,4.8,13,48+fan_top-3.6))
lock=V(0,59,-43)
keeper=pinhole(keeper,lock)
add('CabinKeeper',bore(keeper,keeper_holes,2.25,fan_top-5,7),True)
# Lid, hinge knuckle and cabin handle form one moving print. Through-pin sets either stop.
cap=cyl(148,14.5,3).fuse(ring(148,145.4,7.5,7))
# Hanging wet baffle interrupted at hinge supports only if needed.
cap=cap.fuse(ring(117,114.5,7.5,7))
for x in (-26.8,14.2):cap=cap.cut(box(x,-137,6,12.6,12,20))
cap=cap.fuse(axle(4.8,-13.5,-131,12,27)).cut(axle(2.12,-15,-131,12,30))
# Pad around grip is inside curb. Lid has no fastener piercing the dry roof opening.
cap=cap.fuse(box(-3.2,55,-53,6.4,8,67.6))
pin2=App.Rotation(X,-open_angle).multVec(lock-axis)+axis
for angle in (0,60,120):
    rib=box(-98,-1.5,12.2,196,3,2.4)
    rib.rotate(V(),V(0,0,1),angle)
    cap=cap.fuse(bore(rib,fan_holes+keeper_holes,6,12,4))
for p in (lock,pin2):cap=pinhole(cap,p)
cap=cap.cut(axle(3.1,-155,-131,12,110)).cut(axle(3.1,45,-131,12,110))
add('WeatherLid',cap,True)
z=screen_bottom
screen=ring(69,65,z,3)
for x,y in [(a,b-offset) for a,b in fan_holes]:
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
screen.translate(V(0,offset,0))
add('ScreenGuard',bore(screen,fan_holes,2.25,z-1,5))
roof=box(-165,-165,-roof_skin,330,330,roof_skin).cut(cyl(67,-roof_skin-1,roof_skin+2))
visual('Roof',roof)
fixed=['RainTray','BackingClamp','OffsetFanCarrier','CabinKeeper','ScreenGuard']
for a,b in combinations(fixed,2):assert parts[a].common(parts[b]).Volume<.001,(a,b)
for a in fixed:assert parts[a].common(roof).Volume<.001,a
for angle in (0,.35,.7,1.05,open_angle):
    moved=tilted(cap,angle)
    for n,shape in [(n,parts[n]) for n in fixed]+[('roof',roof)]:
        c=moved.common(shape)
        assert c.Volume<.001,(angle,n,c.Volume,[str(i.BoundBox) for i in c.Solids])
    assert moved.optimalBoundingBox(False).ZMax<25
for a in (0,open_angle):
    pin=axle(1.5,-13,lock.y,lock.z,26)
    assert pin.common(tilted(cap,a)).Volume<.001 and pin.common(keeper).Volume<.001
    print('angle / highest point:',a,tilted(cap,a).optimalBoundingBox(False).ZMax)
for x,y in clamp_holes:
    bolt=cyl(2,x=x,y=y,z=ring_bottom,h=15)
    assert bolt.common(roof).Volume<.001
doc.recompute();doc.saveAs(str(Path('Vent-C.FCStd').resolve()))
Part.export(doc.Objects,'Vent-C-closed.step')
doc.getObject('WeatherLid').Shape=tilted(cap,open_angle);doc.recompute()
Part.export(doc.Objects,'Vent-C-open.step')
sources=list(Path('../reference').glob('*.stp'))+list(Path('reference').glob('*.stp'))
if sources:
    fan=Part.read(str(sources[0]));fan.rotate(V(),X,180);fan.translate(V(0,offset,fan_top-1))
    visual('Fan',fan)
    for n,shape in [(n,parts[n]) for n in fixed]+[('roof',roof)]+[('lid',tilted(cap,a)) for a in (0,.7,open_angle)]:
        assert fan.common(shape).Volume<.001,n
visual('Gasket',ring(109,103,13,1.5))
visual('HingePin',axle(2,-30,-131,12,60))
visual('LockPin',axle(1.5,-13,59,-43,26).fuse(axle(3,-15,59,-43,2)))
visual('MeshDisc',cyl(67.7,fan_bottom-.45,.3,0,offset))
clip=box(-170,-160,-65,170,320,120)
for n in fixed+['WeatherLid']:visual('Section'+n,parts[n].common(clip))
if sources: visual('SectionFan',fan.common(clip))
visual('Handle',cap.common(box(-4,53,-55,8,13,62)))
print('Closed meshes; single-hole clamp, complete roof, moving lid and fan fit checked.')
