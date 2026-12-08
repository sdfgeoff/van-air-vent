"""Revision H. Section coordinates are (radius, height) in mm above the roof."""
from pathlib import Path
from itertools import combinations
import FreeCAD as A, Part, MeshPart
V=A.Vector
doc=A.newDocument('RoofVentH')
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
curb=revolved((53,1.5),[(70,1.5),(70,4),(55.4,6.2),
       ((55.9,8.4),(57.2,10)),(59.2,12),(59.2,13.4),
       ((55.2,13.2),(53,10.0))])
# Flat central top doubles as a print bed face; continuous curved eave around it.
lid=revolved((0,23.5),[(63,23.5),((69.7,20.7),(72.5,14)),
       (72.5,9),(69.7,9),(69.7,14),((67.7,18.8),(63,20.7)),(0,20.7)])
# Four equal supports interrupt the annulus locally. Blind inserts at opposite ends
# keep the lid screws separate from the screws clamping the roof.
posts=[(64,0),(0,64),(-64,0),(0,-64)]
for x,y in posts:
    curb=curb.fuse(cyl(5.2,3.1,12.4,x,y)).cut(cyl(2.8,1.4,6.6,x,y)).cut(cyl(2.05,10,5.6,x,y))
    pad=cyl(4.3,15.5,5.6,x,y).common(cyl(70,15.5,5.6))
    lid=lid.fuse(pad).cut(cyl(1.7,15,11,x,y))
    lid=lid.cut(Part.makeCone(1.7,4.9,3.2,V(x,y,21.6)))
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
fan_source=next(Path('../reference').glob('*.stp'))
fan=Part.read(str(fan_source))
for name,angle,dz in [('Intake',0,-37),('Exhaust',180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,dz))
    for part in parts.values(): clear(f,part)
    mesh(f,'visual/'+name+'.stl')
doc.recompute();doc.saveAs(str(Path('Vent-H.FCStd').resolve()))
Part.export(doc.Objects,'Vent-H.step')
print('Verified 3 single solids and closed print meshes, roof clearance and both fan orientations.')
