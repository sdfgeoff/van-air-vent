"""Revision J. Section coordinates are (radius, height) in mm above the roof."""
from pathlib import Path
from itertools import combinations
from math import sin, cos, radians, sqrt, acos, tan
import FreeCAD as A, Part, MeshPart
V=A.Vector
doc=A.newDocument('RoofVentJ')
for folder in ['print','visual']: Path(folder).mkdir(exist_ok=True)
def revolved(start, segments):
    def v(p): return V(p[0],0,p[1])
    pos=start; edges=[]
    for seg in [*segments,start]:
        if isinstance(seg[0],tuple):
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
root=tangent_root((70,4),(50.8,6.2),(55.2,12),3)
profile=[(70,1.5),(70,4),*root,(55.2,12),(55.2,13.4),(53,13.4),
         ((53-4/sqrt(2),9.4+4/sqrt(2)),(49,9.4)),(49,5.5),
         ((53-4/sqrt(2),5.5-4/sqrt(2)),(53,1.5))]
curb=revolved((55,1.5),profile)
# Flat central top doubles as a print bed face; continuous curved eave around it.
lid=revolved((0,23.5),[(63,23.5),((69.7,20.7),(72.5,14)),
       (72.5,9),(69.7,9),(69.7,14),((67.7,18.8),(63,20.7)),(0,20.7)])
# Broad freestanding seats rise from the flange outside the drainage annulus.
# The root flares in both directions; the smaller lid pad sits flat on its top.
def rounded_wire(x0,x1,half_width,z):
    blank=Part.makeBox(x1-x0,2*half_width,1,V(x0,-half_width,z))
    blank=blank.makeFillet(2.5,[e for e in blank.Edges if e.BoundBox.ZLength>.99])
    return min(blank.Faces,key=lambda f:f.CenterOfMass.z).OuterWire
seat=Part.makeLoft([rounded_wire(54,69.7,10,2.2),
                    rounded_wire(55,69.1,8,7),rounded_wire(57,68.7,6.5,15.5)],True,True)
seat=seat.cut(cyl(59.5,0,20))
pad=Part.makeLoft([rounded_wire(58,68.3,5.8,15.5),rounded_wire(57,68.4,6,21.0)],True)
posts=[]
for angle in range(0,360,45):
    x,y=64*cos(radians(angle)),64*sin(radians(angle))
    posts.append((x,y))
    for original,is_curb in [(seat,True),(pad,False)]:
        piece=original.copy();piece.rotate(V(),V(0,0,1),angle)
        if is_curb: curb=curb.fuse(piece)
        else: lid=lid.fuse(piece)
    curb=curb.cut(cyl(2.8,1.4,6.6,x,y)).cut(cyl(2.05,10,5.6,x,y))
    lid=lid.cut(cyl(1.7,15,11,x,y)).cut(Part.makeCone(1.7,4.9,3.2,V(x,y,21.6)))
# One cabin mount clamps the roof and carries both the mesh and the fan.
mount=Part.makeBox(144,144,8,V(-72,-72,-11))
mount=mount.makeFillet(9,[e for e in mount.Edges if e.BoundBox.ZLength>7.99])
mount=mount.fuse(cyl(70,-3,2)).cut(Part.makeCone(65,53,10,V(0,0,-11)))
mount=mount.cut(cyl(67.8,-11.01,.56))
for x,y in posts:
    mount=mount.cut(cyl(2.25,-12,14,x,y)).cut(cyl(4.3,-11.1,5.1,x,y))
for x in [-62.25,62.25]:
    for y in [-62.25,62.25]: mount=mount.cut(cyl(2.8,-11.1,6.1,x,y))
parts={'Lid':lid,'Curb':curb,'InternalMount':mount}
for name,shape in parts.items():
    shape=shape.removeSplitter(); parts[name]=shape
    assert shape.isValid() and len(shape.Solids)==1,name
    obj=doc.addObject('PartDesign::Feature',name); obj.Shape=shape
    mesh(shape,'visual/'+name+'.stl')
    bed=shape.copy()
    if name=='Lid': bed.rotate(V(),V(1,0,0),180)
    bed.translate(V(0,0,-bed.BoundBox.ZMin))
    mesh(bed,'print/'+name+'.stl')
roof=Part.makeBox(194,194,1,V(-97,-97,-1)).cut(cyl(53,-2,4))
for x,y in posts: roof=roof.cut(cyl(2.5,-2,4,x,y))
mesh(roof,'visual/Roof.stl')
def clear(a,b): assert a.common(b).Volume<.002,(a.BoundBox,b.BoundBox,a.common(b).Volume)
for a,b in combinations([*parts.values(),roof],2): clear(a,b)
# Full-circle clearance gauge follows the pan slope, 0.1 mm above it.
def floor_z(r): return 4+(70-r)*2.2/(70-50.8)
r1,r2=55.4,59.4
gauge=revolved((r1,floor_z(r1)+.1),[(r2,floor_z(r2)+.1),(r2,floor_z(r2)+5.1),(r1,floor_z(r1)+5.1)])
for name in ('Curb','Lid'): clear(gauge,parts[name])
mesh(gauge,'visual/Passage.stl')
# Eight radial outlets lie midway between mounting feet.
outlet=revolved((59.4,floor_z(59.4)+.1),[(70,floor_z(70)+.1),(70,floor_z(70)+3.1),(59.4,floor_z(59.4)+3.1)])
sector=Part.makeBox(75,3,18,V(0,-1.5,0)).common(outlet)
for angle in range(0,360,45):
    test=sector.copy();test.rotate(V(),V(0,0,1),angle+22.5)
    for name in ('Curb','Lid'): clear(test,parts[name])
print('Clear annular water path 4 mm wide by 5 mm high, with eight outward routes.')
fan_source=next(Path('../reference').glob('*.stp'))
fan=Part.read(str(fan_source))
for name,angle,dz in [('Intake',0,-37),('Exhaust',180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,dz))
    for part in parts.values(): clear(f,part)
    mesh(f,'visual/'+name+'.stl')
doc.recompute();doc.saveAs(str(Path('Vent-J.FCStd').resolve()))
Part.export(doc.Objects,'Vent-J.step')
print('Verified 3 single solids and closed print meshes, roof clearance and both fan orientations.')
