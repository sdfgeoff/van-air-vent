"""Revision B • all geometry in mm relative to exterior roof skin."""
from pathlib import Path
from itertools import combinations
from math import pi, cos, sin
import FreeCAD as App, Part, Mesh, MeshPart
V = App.Vector
doc = App.newDocument("RoofVentB")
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
roof_holes=circle(121,8,pi/8)
fan_holes=[(x,y) for x in (-62.25,62.25) for y in (-62.25,62.25)]
keeper_holes=[(-13,84),(13,84)]
fan_top=7.5
fan_bottom=fan_top-27
screen_bottom=fan_bottom-3
# Wet tray, curb and recessed fan seat are one piece. No hole through wet sealing ledge.
tray=revolve([(67,7.5),(99.7,7.5),(101,bedding),(143,bedding),(143,4.2),
    (109,6.1),(109,13),(103,13),(103,11),(67,11)])
for x,y in fan_holes+keeper_holes:
    tray=tray.fuse(cyl(5.3,10.9,2.35,x,y))
tray=bore(tray,fan_holes+keeper_holes,2.8,7.4,5.25)
tray=tray.cut(box(-4.8,73.5,0,9.6,20,20)) # dry operating slot
tray=bore(bore(tray,roof_holes,6.1,4.75,4),roof_holes,2.8,0,9)
# A front splash wall, between the downturned outer skirt and the inner baffle.
frontwall=ring(142,140,4,9).common(box(-150,-150,0,300,95,20))
tray=tray.fuse(frontwall.cut(axle(3.1,-155,-131,12,310)))
for x in (-26,15):
    tray=tray.fuse(box(x,-134,4,11,6,8)).fuse(axle(5,x,-131,12,11))
tray=tray.cut(axle(2.12,-40,-131,12,80))
add('TrayAndFanSeat',tray)
add('RoofBackingRing',bore(ring(134,103,-roof_skin-5,5),roof_holes,2.8,-roof_skin-6,8))
# Pilot inserts are installed from the cabin in the tray; keeper is separately replaceable.
keeper=box(-20,73.5,3.5,40,21,4).cut(box(-4.8,73,-35,9.6,23,50))
# Join the two feet on the front edge, well outside the tongue sweep.
keeper=keeper.fuse(box(-20,70,3.5,40,4.5,4))
for x in (-10,5.2):
    keeper=keeper.fuse(box(x,75,-32,4.8,17,36))
lock=V(0,84,-27)
keeper=pinhole(keeper,lock)
add('CabinKeeper',bore(keeper,keeper_holes,2.25,2,8),True)
# Lid, hinge knuckle and cabin handle form one moving print. Through-pin sets either stop.
cap=cyl(148,14.5,3).fuse(ring(148,145.4,7.5,7))
# Hanging wet baffle interrupted at hinge supports only if needed.
cap=cap.fuse(ring(117,114.5,7.5,7))
for x in (-26.8,14.2):cap=cap.cut(box(x,-137,6,12.6,12,20))
cap=cap.fuse(axle(4.8,-13.5,-131,12,27)).cut(axle(2.12,-15,-131,12,30))
# Pad around grip is inside curb. Lid has no fastener piercing the dry roof opening.
cap=cap.fuse(box(-3.2,78,-40,6.4,12,54.6))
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
spacer=bore(Part.makeBox(140,140,5,V(-70,-70,2.5)).cut(cyl(67,0,10)),fan_holes,2.25,1,10)
add('Optional5mmSpacer',spacer)
# CAD default is the high position; optional spacer is exported separately.
fixed=['TrayAndFanSeat','RoofBackingRing','CabinKeeper','ScreenGuard']
for a,b in combinations(fixed,2):assert parts[a].common(parts[b]).Volume<.001,(a,b)
for angle in (0,.35,.7,1.05,open_angle):
    moved=tilted(cap,angle)
    for n in fixed:
        clash=moved.common(parts[n]).Volume
        assert clash<.001,(angle,n,clash,[str(t.BoundBox) for t in moved.common(parts[n]).Solids])
    assert moved.optimalBoundingBox(False).ZMax<25
for a in (0,open_angle):
    s=tilted(cap,a); print('lid angle / maximum installed height',a,s.optimalBoundingBox(False).ZMax)
    pin=axle(1.5,-13,lock.y,lock.z,26)
    assert pin.common(s).Volume<.001 and pin.common(keeper).Volume<.001
doc.removeObject('Optional5mmSpacer')
doc.recompute();doc.saveAs(str(Path('Vent-B.FCStd').resolve()))
Part.export(doc.Objects,'Vent-B-closed.step')
openobj=doc.getObject('WeatherLid');openobj.Shape=tilted(cap,open_angle);doc.recompute()
Part.export(doc.Objects,'Vent-B-open.step')
# External reference, downloadable from Noctua. Check high and lowered placements.
sources=list(Path('../reference').glob('*.stp'))+list(Path('reference').glob('*.stp'))
if sources:
    fan=Part.read(str(sources[0]));fan.rotate(V(),X,180);fan.translate(V(0,0,fan_top-1))
    visual('Fan',fan)
    for dz in (0,-5):
        f=fan.translated(V(0,0,dz))
        objects=[tray,keeper,cap,parts['RoofBackingRing'],parts['ScreenGuard'].translated(V(0,0,dz))]
        if dz: objects.append(spacer)
        for i,s in enumerate(objects):assert f.common(s).Volume<.001,(dz,i)
# Drawing meshes for assembly and mechanism animation
visual('Roof',box(-162,-161,-roof_skin,324,322,roof_skin).cut(cyl(103,-4,6)).cut(Part.makeCompound([cyl(2.8,-4,6,x,y) for x,y in roof_holes])))
visual('Gasket',ring(109,103,13,1.5))
visual('HingePin',axle(2,-30,-131,12,60))
visual('LockPin',axle(1.5,-13,84,-27,26).fuse(axle(3,-15,84,-27,2)))
visual('MeshDisc',cyl(67.7,fan_bottom-.45,.3))
print('Print meshes closed; high/low fan fits, mechanism samples and index pin positions passed.')

# Half section for the final assembly view; positive X half removed.
clip=box(-170,-160,-65,170,320,120)
for n in ('TrayAndFanSeat','RoofBackingRing','CabinKeeper','ScreenGuard','WeatherLid'):
    visual('Section'+n,parts[n].common(clip))
if sources:visual('SectionFan',fan.common(clip))

visual('Handle',cap.common(box(-4,74,-45,8,20,51)))
