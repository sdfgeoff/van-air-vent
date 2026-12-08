"""Revision U. Section coordinates are (radius, height) in mm above the roof."""
from pathlib import Path
from itertools import combinations
from math import sin, cos, radians, sqrt, acos, tan
import FreeCAD as A, Part, MeshPart
V=A.Vector
doc=A.newDocument('RoofVentU')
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
# Curb: flat bedding flange, sloping annular pan and rounded crest.
crest=15.87
mesh_base=14.25
boss_plane=mesh_base+.30
curb=revolved((50,1.5),[(73,1.5),(73,3.25),((72.85,3.60),(72.5,3.75)),
 (71.1,4.65),((70.45,5.40),(70.55,6.55)),(71.85,14.45),
 ((72.18,15.32),(72,crest)),(70.95,crest),(70.95,12.9),(66.4,12.9),
 [(62,12.3),(57,8.3),(52,7.8)],[(49,7.5),(48,6.4),(48,4.2)],(48,3.5),
 ((48.55,2.15),(49.85,1.51))])
# Shell turns down only at its perimeter; a rolled edge sheds runoff.
lid=revolved((0,30),[(76.57,30),((76.95,29.924),(77.2771,29.7071)),(85.1071,21.8771),
 ((85.324,21.553),(85.4,21.17)),(85.4,12.9),((84,11.5),(82.6,12.9)),
 (82.6,20.68),((82.524,21.063),(82.3071,21.3871)),(76.4871,27.2071),
 ((76.163,27.424),(75.78,27.5)),(45,27.5),
 [(34,27.5),(28,26.5),(23,22)],[(19,18.4),(19.5,7),(19.5,-5.8)],
 ((19.15,-6.65),(18.3,-7)),(0,-7)])
head_z=boss_plane-12
def underside_seat(x,y,offset=0):
    plane=head_z+offset-.3
    return cyl(4.3,-8,8+plane,x,y).fuse(Part.makeCone(4.3,2.25,2.05,V(x,y,plane))).fuse(cyl(2.25,plane+2,15,x,y))
# Split the central fairing at the mesh and clamp it with one blind M4 screw.
tip=lid.common(cyl(34,-8,8+mesh_base)).cut(underside_seat(0,0))
lid=lid.cut(cyl(34,-8,8+boss_plane)).cut(cyl(2.85,boss_plane-.05,5.55))
lower=cyl(70.65,12.9,1.35).cut(cyl(66.7,12.8,1.65))
upper=revolved((66.7,boss_plane),[(70.65,boss_plane),(70.65,crest),
 (69.8,crest),(66.7,15.35)])
# A lofted, broad-rooted integral lug reaches from bore wall to driver axis.
def ear_ring(z,c,rx,ry):
    w=Part.Wire([Part.makeCircle(rx,V())]); m=A.Matrix();m.A22=ry/rx
    w=w.transformGeometry(m);w.translate(V(c,0,z));return w
ear=Part.makeLoft([ear_ring(1.5,47.5,10,6.2),ear_ring(5.5,47,10.75,7),
                   ear_ring(10,46.2,10,6.8),ear_ring(mesh_base,43.25,7.1,6)],True)
# Root radius eases the screw boss into the closed cap.
boss=revolved((0,boss_plane),[(6.4,boss_plane),(6.4,24.5),
 ((7.28,26.62),(9.4,27.5)),(9.4,28),(0,28)])
boss.translate(V(42.5,0,0))
for deg in range(0,360,90):
    x,y=42.5*cos(radians(deg)),42.5*sin(radians(deg))
    e=ear.copy();e.rotate(V(),V(0,0,1),deg)
    p=boss.copy();p.rotate(V(),V(0,0,1),deg)
    curb=curb.fuse(e).cut(underside_seat(x,y))
    lid=lid.fuse(p).cut(cyl(2.85,boss_plane-.05,5.55,x,y))
posts=[(62.5*cos(radians(i)),62.5*sin(radians(i))) for i in range(0,360,45)]
# Keep a full wall around each roof insert where the outer drain scallop passes.
for x,y in posts:
    land=cyl(6.2,1.5,7.2,x,y)
    top=[e for e in land.Edges if abs(e.BoundBox.ZMin-8.7)<1e-6]
    land=land.makeFillet(1.2,top)
    curb=curb.fuse(land).cut(cyl(2.85,1.4,5.3,x,y))
# Cabin mount clamps the roof and carries the removable fan stack.
mount=Part.makeBox(142,142,8,V(-71,-71,-11))
mount=mount.makeFillet(9,[e for e in mount.Edges if e.BoundBox.ZLength>7.99])
mount=mount.fuse(cyl(70,-3,2)).cut(Part.makeCone(57.5,50,10,V(0,0,-11)))
mount=mount.cut(cyl(66,-11.01,.85))
for x,y in posts:
    mount=mount.fuse(cyl(6.2,-11,7.5,x,y))
    mount=mount.cut(cyl(2.25,-12,14,x,y)).cut(Part.makeCone(4.3,2.25,2.05,V(x,y,-11)))
for x in [-52.5,52.5]:
    for y in [-52.5,52.5]: mount=mount.fuse(cyl(6,-11,2,x,y)).cut(cyl(2.85,-11.1,5.6,x,y))
# Cabin-side grille carries the mesh on its flat face. An annular groove
# accepts compressible spline. The frame stands off from the fan on four pads.
guard=Part.makeBox(142,142,5,V(-71,-71,-51))
guard=guard.makeFillet(9,[e for e in guard.Edges if e.BoundBox.ZLength>4.99])
guard=guard.cut(cyl(62,-52,7))
groove=cyl(66.3,-51.1,3.35).cut(cyl(63.3,-51.2,3.5))
guard=guard.cut(groove)
grid=cyl(62.5,-51,3.6)
bars=[]
for deg in [0,60,120]:
    bar=Part.makeBox(126,2.0,3.6,V(-63,-1,-51));bar.rotate(V(),V(0,0,1),deg);bars.append(bar)
for i in range(1,8):
    r=8.1*i
    bars.append(cyl(r+.8,-51,3.6).cut(cyl(r-.8,-51.1,3.8)))
web=bars[0].multiFuse(bars[1:]).common(grid)
guard=guard.fuse(web)
for x in [-52.5,52.5]:
    for y in [-52.5,52.5]:
        guard=guard.fuse(cyl(6,-46.1,8.1,x,y))
        guard=guard.cut(cyl(4.3,-51.1,8.8,x,y)).cut(Part.makeCone(4.3,2.25,2.05,V(x,y,-42.3))).cut(cyl(2.25,-42,5,x,y))
# The perimeter mates to the cabin mount so bugs cannot go around the grille
# through the fan corners. Allow 1 mm compressed gasket and a sealable cable slot.
def rounded_square(width,radius,z,height):
    body=Part.makeBox(width,width,height,V(-width/2,-width/2,z))
    return body.makeFillet(radius,[e for e in body.Edges if e.BoundBox.ZLength>height-.01])
skirt=rounded_square(142,9,-46.4,34.4).cut(rounded_square(136,6,-46.5,35))
skirt=skirt.cut(Part.makeBox(8,8,7,V(66,-4,-18)))
guard=guard.fuse(skirt)
parts={'Lid':lid,'Curb':curb,'InternalMount':mount,'ScreenGuard':guard,'FairingTip':tip,'LowerRing':lower,'UpperRing':upper}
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

screen=cyl(70.45,mesh_base,.30)
for x,y in [(0,0),(42.5,0),(-42.5,0),(0,42.5),(0,-42.5)]:
    screen=screen.cut(cyl(2.25,mesh_base-.1,.5,x,y))
for part in parts.values(): clear(screen,part)
mesh(screen,'visual/ScreenEnvelope.stl')
fan_source=next(Path('../reference/120mm').glob('*.stp'))
fan=Part.read(str(fan_source))
for name,angle,dz in [('Intake',0,-37),('Exhaust',180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,dz))
    for part in parts.values(): clear(f,part)
    mesh(f,'visual/'+name+'.stl')
    print(name,'fairing clearance mm:',round(f.distToShape(tip)[0],2),flush=True)

doc.recompute();doc.saveAs(str(Path('Vent-U.FCStd').resolve()))
Part.export(doc.Objects,'Vent-U.step')
print('Verified 7 single solids and closed print meshes, roof clearance and both fan orientations.')
