"""Revision Q. Section coordinates are (radius, height) in mm above the roof."""
from pathlib import Path
from itertools import combinations
from math import sin, cos, radians, sqrt, acos, tan
import FreeCAD as A, Part, MeshPart
V=A.Vector
doc=A.newDocument('RoofVentQ')
for folder in ['print','visual']: Path(folder).mkdir(exist_ok=True)
def revolved(start, segments):
    def v(p): return V(p[0],0,p[1])
    pos=start; edges=[]
    for seg in [*segments,start]:
        if len(seg)>2:
            curve=Part.BezierCurve(); curve.setPoles([v(pos)]+[v(p) for p in seg]); end=seg[-1]
            edges.append(curve.toShape())
        elif isinstance(seg[0],tuple):
            mid,end=seg
            edges.append(Part.Arc(v(pos),v(mid),v(end)).toShape())
        else:
            end=seg
            edges.append(Part.makeLine(v(pos),v(end)))
        pos=end
    return Part.Face(Part.Wire(edges)).revolve(V(),V(0,0,1),360)
def cyl(r,z,h,x=0,y=0): return Part.makeCylinder(r,h,V(x,y,z))
def mesh(shape,path):
    m=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.09,AngularDeflection=.14,Relative=False)
    if path.startswith('print/'): assert m.isSolid(),path
    m.write(path)
# The curl overhangs the wet face. Its sloping underside prints upward from the wall.
# Construct an exact tangent R3 arc from the draining floor to the lip's underside.
def tangent_root(before,corner,after,radius):
    center_vertex=V(*corner,0)
    u=(V(*before,0)-center_vertex).normalize()
    v=(V(*after,0)-center_vertex).normalize()
    half=acos(u.dot(v))/2
    bisector=(u+v).normalize()
    t=radius/tan(half)
    points=[center_vertex+u*t,center_vertex+bisector*(radius/sin(half)-radius),center_vertex+v*t]
    a,m,b=[(p.x,p.y) for p in points]
    return a,(m,b)
root=tangent_root((70,4),(49.3,6.2),(53.7,12),3)
profile=[(70,1.5),(70,4),*root,(53.7,12),(53.7,13.4),(51,13.4),
         ((51-3/sqrt(2),10.4+3/sqrt(2)),(48,10.4)),(48,3.5),
         ((50-2/sqrt(2),3.5-2/sqrt(2)),(50,1.5))]
curb=revolved((55,1.5),profile)
edge=[e for e in curb.Edges if abs(e.BoundBox.ZMin-4)<1e-6 and e.BoundBox.ZLength<1e-6]
assert len(edge)==1
curb=curb.makeFillet(1.2,edge)
# Flat central top doubles as a print bed face; continuous curved eave around it.
# One meridian, split after revolving. Horizontal end tangents and collinear
# end controls give a smooth join to the flat lid and a rounded centre tip.
# Flat Ø136 crown and two smoothly sloped meridians form the canopy.
# A rolled R1.4 drip edge bottoms 10.5 mm above the valley floor.
blank=revolved((0,29),[(73,29),[(79,29),(90,17),(90,11.9)],
       ((88.6,10.5),(87.2,11.9)),[(87.2,16),(77,26.2),(73,26.2)],(48,26.2),
       [(36,26.2),(27,26.2),(20.0,14),(20,-2),(20,-5.8)],
       ((19.65,-6.65),(18.8,-7)),(0,-7)])
lid=blank.cut(cyl(42,-10,23.65)).cut(cyl(2.85,13.55,5.6))
tip=blank.common(cyl(41,-8,21.4)).cut(cyl(2.25,-8,23)).cut(cyl(4.3,-7.1,8.3)).cut(Part.makeCone(4.3,2.25,2.05,V(0,0,1.2)))
# A common round section spans the mesh plane. It stays vertical through
# the joint, so neither intake nor exhaust sees an upstream-facing step.
# Units here are in the final installed frame, with the screw at radius 62.5.
def ellipse_wire(z,rx,ry):
    wire=Part.Wire([Part.makeCircle(rx,V(0,0,z))])
    scale=A.Matrix();scale.A22=ry/rx
    wire=wire.transformGeometry(scale)
    wire.translate(V(seam_center,0,0))
    return wire
seam_center=63.96
rx,ry=6.0,6.0
seam=ellipse_wire(10,rx,ry)
# Keep the same inner drainage radius while spreading the foot sideways
# on the sloped pan. Ease back to the round section before the mesh joint.
seat=Part.makeLoft([ellipse_wire(2.2,rx,11),ellipse_wire(5,rx,8.3),
                    ellipse_wire(7,rx,6.6),ellipse_wire(9,rx,6.05),seam],True)
seat=seat.fuse(Part.Face(seam).extrude(V(0,0,3.4)))
# Revolve a true quarter-round into the canopy to the
# matched circle. The root has a true R2.5 in every radial section.
R=2.5
pad=revolved((0,13.65),[(ry,13.65),(ry,26.2-R),
    ((ry+R-R/sqrt(2),26.2-R+R/sqrt(2)),(ry+R,26.2)),
    (ry+R,26.65),(0,26.65)])
pad.translate(V(seam_center,0,0))
# Narrow bridges flare in plan at each joint. Their flat undersides leave
# room to clean or inspect the circular drainage channel from either side.
def bridge_shape():
    def p(x,y): return V(x,y,11.85)
    e=[]
    def line(a,b): e.append(Part.makeLine(p(*a),p(*b)))
    def arc(a,m,b): e.append(Part.Arc(p(*a),p(*m),p(*b)).toShape())
    line((53,-4.8),(53,4.8))
    arc((53,4.8),(55.2,2.7),(57.2,2.5))
    arc((57.2,2.5),(59.4,2.9),(61.1,4.8))
    line((61.1,4.8),(61.1,-4.8))
    arc((61.1,-4.8),(59.4,-2.9),(57.2,-2.5))
    arc((57.2,-2.5),(55.2,-2.7),(53,-4.8))
    return Part.Face(Part.Wire(e)).extrude(V(0,0,1.55))
bridge=bridge_shape()
bridge.translate(V(-1.5,0,0))
posts=[]
for angle in range(0,360,45):
    x,y=62.5*cos(radians(angle)),62.5*sin(radians(angle))
    posts.append((x,y))
    for original,is_curb in [(seat,True),(bridge,True),(pad,False)]:
        piece=original.copy();piece.rotate(V(),V(0,0,1),angle)
        if is_curb: curb=curb.fuse(piece)
        else: lid=lid.fuse(piece)
    curb=curb.fuse(cyl(4.15,13.3,.35,x,y))
    curb=curb.cut(cyl(2.85,1.4,5.3,x,y)).cut(cyl(2.85,8.1,5.65,x,y))
    lid=lid.cut(cyl(2.25,13.55,17,x,y)).cut(cyl(4.3,25.2,5,x,y)).cut(Part.makeCone(2.25,4.3,2.05,V(x,y,23.15)))
# One cabin mount clamps the roof and carries both the mesh and the fan.
mount=Part.makeBox(144,144,8,V(-72,-72,-11))
mount=mount.makeFillet(9,[e for e in mount.Edges if e.BoundBox.ZLength>7.99])
mount=mount.fuse(cyl(70,-3,2)).cut(Part.makeCone(65,50,10,V(0,0,-11)))
mount=mount.cut(cyl(67.8,-11.01,.56))
for x,y in posts:
    mount=mount.fuse(cyl(6.2,-11,7.5,x,y))
    mount=mount.cut(cyl(2.25,-12,14,x,y)).cut(Part.makeCone(4.3,2.25,2.05,V(x,y,-11)))
for x in [-62.25,62.25]:
    for y in [-62.25,62.25]: mount=mount.cut(cyl(2.85,-11.1,5.6,x,y))
# Four identical cupped bearing washers sit under the four fan screw heads.
washer=cyl(5.75,0,2.5).cut(cyl(2.25,-.1,2.7)).cut(Part.makeCone(4,2.25,1.75,V()))
mesh(washer,'print/FanSeat-x4.stl')
parts={'Lid':lid,'Curb':curb,'InternalMount':mount,'FairingTip':tip}
for name,shape in parts.items():
    shape=shape.removeSplitter(); parts[name]=shape
    assert shape.isValid() and len(shape.Solids)==1,name
    obj=doc.addObject('PartDesign::Feature',name); obj.Shape=shape
    mesh(shape,'visual/'+name+'.stl')
    bed=shape.copy()
    if name in ('Lid','FairingTip'): bed.rotate(V(),V(1,0,0),180)
    bed.translate(V(0,0,-bed.BoundBox.ZMin))
    mesh(bed,'print/'+name+'.stl')
roof=Part.makeBox(194,194,1,V(-97,-97,-1)).cut(cyl(50,-2,4))
for x,y in posts: roof=roof.cut(cyl(2.5,-2,4,x,y))
mesh(roof,'visual/Roof.stl')
def clear(a,b): assert a.common(b).Volume<.002,(a.BoundBox,b.BoundBox,a.common(b).Volume)
for a,b in combinations([*parts.values(),roof],2): clear(a,b)
# Full-circle clearance gauge follows the pan slope, 0.1 mm above it.
def floor_z(r): return 4+(70-r)*2.2/(70-49.3)
r1,r2=53.9,57.9
gauge=revolved((r1,floor_z(r1)+.1),[(r2,floor_z(r2)+.1),(r2,floor_z(r2)+6.1),(r1,floor_z(r1)+6.1)])
for name in ('Curb','Lid'): clear(gauge,parts[name])
mesh(gauge,'visual/Passage.stl')
# Eight radial outlets lie midway between mounting feet.
outlet=revolved((57.9,floor_z(57.9)+.1),[(70,floor_z(70)+.1),(70,floor_z(70)+3.1),(57.9,floor_z(57.9)+3.1)])
sector=Part.makeBox(75,3,18,V(0,-1.5,0)).common(outlet)
for angle in range(0,360,45):
    test=sector.copy();test.rotate(V(),V(0,0,1),angle+22.5)
    for name in ('Curb','Lid'): clear(test,parts[name])
print('Clear annular water path 4 mm wide by 6 mm high, with eight outward routes.')
# Envelope of a compressed 0.25 mm mesh; holes slip over hard stops.
screen=cyl(69,13.4,.25).cut(cyl(2.25,13,1))
for x,y in posts: screen=screen.cut(cyl(4.45,13,1,x,y))
for part in parts.values(): clear(screen,part)
mesh(screen,'visual/ScreenEnvelope.stl')
fan_source=next(Path('../reference').glob('*.stp'))
fan=Part.read(str(fan_source))
for name,angle,dz in [('Intake',0,-37),('Exhaust',180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,dz))
    for part in parts.values(): clear(f,part)
    mesh(f,'visual/'+name+'.stl')
    print(name,'fairing clearance mm:',round(f.distToShape(parts['FairingTip'])[0],2),flush=True)
doc.recompute();doc.saveAs(str(Path('Vent-Q.FCStd').resolve()))
Part.export(doc.Objects,'Vent-Q.step')
print('Verified 4 single solids and closed print meshes, roof clearance and both fan orientations.')
