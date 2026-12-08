"""Revision F • all geometry in mm relative to exterior roof skin."""
from pathlib import Path
from itertools import combinations
from math import pi, cos, sin
import FreeCAD as App, Part, Mesh, MeshPart
V = App.Vector
doc = App.newDocument("RoofVentF")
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
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
# All dimensions in mm from outer skin; vehicle front = negative Y.
roof_skin=1.0
bedding=1.5
def outline(x,ymin,ymax,z):
    pts=[V(a,b,z) for a,b in [(-x,ymin),(x,ymin),(x,ymax),(-x,ymax),(-x,ymin)]]
    return Part.makePolygon(pts)
def rounded(x,lo,hi,z,h,r):
    b=box(-x,lo,z,2*x,hi-lo,h)
    return b.makeFillet(r,[e for e in b.Edges if e.BoundBox.ZLength>h-.01])
def blade(x,y,X,Y,z,top,width):
    from math import hypot
    d=hypot(X-x,Y-y);u=width*(Y-y)/d/2;v=-width*(X-x)/d/2
    pts=[V(a,b,z) for a,b in [(x+u,y+v),(X+u,Y+v),(X-u,Y-v),(x-u,y-v),(x+u,y+v)]]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0,0,top-z))
roof_mount=[(sx*x,sy*y) for x,y in [(52,78),(27,89)] for sx in (-1,1) for sy in (-1,1)]
hood_mount=[(x,y) for x in (-55,55) for y in (-58,141)]
module_mount=[(-86,0),(86,0)]
fan_holes=[(x,y) for x in (-62.25,62.25) for y in (-62.25,62.25)]
ring_bottom=-roof_skin-8
fan_top=ring_bottom-6
fan_bottom=fan_top-27
screen_bottom=fan_bottom-3
pan=rounded(67,-96,169,bedding,6.1,13)
slope=Part.makeLoft([outline(67,-96,169,3.1),outline(54,-54,54,7.4)],True)
tray=pan.common(slope.fuse(box(-122,-110,bedding,244,284,1.61)))
tray=tray.fuse(cyl(56,3.0,9.7)).cut(cyl(53,-2,18))
for x,y in hood_mount: tray=tray.fuse(cyl(5.7,2.2,17.3,x,y))
tray=bore(tray,hood_mount,2.05,13.4,7)
for x,y in roof_mount:tray=tray.fuse(cyl(6.7,2.1,2.65,x,y))  # flat bearing lands at sloping edges
tray=bore(bore(tray,roof_mount,6.15,4.6,5),roof_mount,2.75,0,10)
add('DrainingPan',tray)
# Flat exterior face prints down. Side skirts shelter the floor drains without closing them.
hood=rounded(72.5,-102,175,19.5,3,17)
walls=rounded(72.5,-102,175,3,16.55,17).cut(rounded(69.5,-99,172,2,20,14))
walls=walls.cut(box(-130,159,2,260,25,9.5))
hood=hood.fuse(walls).fuse(ring(63,60.6,10.8,8.75))
for x in range(-48,49,16):
    a=blade(x,101,x+10.5,116,8.1,19.55,2.4)
    b=blade(x+10.5,116,x-10.5,143,8.1,19.55,2.4)
    c=blade(x-10.5,143,x,159,8.1,19.55,2.4)
    hood=hood.fuse(a).fuse(b).fuse(c)
for y in (-72,-38,52,84):
    rib=box(-66,y,17.3,132,2.8,2.25)
    hood=hood.fuse(rib)
# Cut the posts' matching clearance in hanging features, retain the roof panel.
for x,y in hood_mount:hood=hood.cut(cyl(6.1,2,17.5,x,y))
hood=bore(hood,hood_mount,1.7,18.9,5)
for x,y in hood_mount:hood=hood.cut(Part.makeCone(1.7,3.25,1.55,V(x,y,20.95)))
add('ChevronHood',hood,True)
back=bore(rounded(67,-99,99,ring_bottom,8,10).cut(cyl(53,ring_bottom-1,10)),roof_mount,2.75,ring_bottom-1,10)
back=bore(back,[(0,-86),(0,86)],2.8,ring_bottom-.1,6)
add('BackingRing',back)
def module_flange(z):
    sh=ring(76,65,z,6)
    for x,y in module_mount:
        sh=sh.fuse(box(min(x,0),-7,z,abs(x),14,6).cut(cyl(72,z-1,8))).fuse(cyl(7,z,6,x,y))
    return bore(sh,module_mount,2.25,z-1,8)
carrier=module_flange(fan_top)
for x,y in fan_holes:
    ang=__import__('math').degrees(__import__('math').atan2(y,x))
    arm=box(73,-5,fan_top,16,10,6);arm.rotate(V(),V(0,0,1),ang)
    carrier=carrier.fuse(arm).fuse(cyl(5.5,fan_top,6,x,y))
carrier=carrier.cut(cyl(68,fan_top-.01,.46))  # optional upstream mesh seat (intake)
carrier=bore(carrier,fan_holes,2.8,fan_top-.1,5.55)
carrier.rotate(V(),V(0,0,1),90)
add('FanCarrier',carrier)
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
roof=bore(box(-165,-145,-roof_skin,330,348,roof_skin).cut(cyl(53,-4,6)),roof_mount,2.75,-4,6)
# Envelope includes bonded washer and low head, stainless shank, lower washer and locknut.
fast=[]
for x,y in roof_mount:
    fast.extend([cyl(2.5,-19,23.6,x,y),cyl(6,4.6,1.2,x,y),cyl(4.9,5.8,3.7,x,y),
                 cyl(5.8,-10,1,x,y),cyl(4.9,-16,6,x,y)])
hardware=Part.makeCompound(fast)
visual('ThroughBolts',hardware);visual('Roof',roof)
for (a,sa),(b,sb) in combinations(list(parts.items())+[('roof',roof),('fasteners',hardware)],2):
    clash=sa.common(sb)
    assert clash.Volume<.002,(a,b,clash.Volume,[str(c.BoundBox) for c in clash.Solids])
doc.recompute();doc.saveAs(str(Path('Vent-F.FCStd').resolve()))
Part.export(doc.Objects,'Vent-F.step')
sources=list(Path('../reference').glob('*.stp'))+list(Path('reference').glob('*.stp'))
if sources:
    f=Part.read(str(sources[0]))
    for name,angle,shift in [('FanIntake',0,fan_top-26),('FanExhaust',180,fan_top-1)]:
        fan=f.copy();fan.rotate(V(),V(1,0,0),angle);fan.translate(V(0,0,shift))
        for n,shape in list(parts.items())+[('roof fasteners',hardware)]:assert fan.common(shape).Volume<.002,(name,n)
        visual(name,fan)
visual('IntakeMesh',cyl(67.7,fan_top,.30))
visual('MeshDisc',cyl(67.7,fan_bottom-.45,.3))
clip=box(-160,-160,-65,160,355,130)
for n in parts:visual('Section'+n,parts[n].common(clip))
print('Five closed single-solid STLs. Roof, fasteners and both fan orientations checked.')
