"""Check nominal hardware envelopes and sample the as-built flow passage in mm."""
import FreeCAD as A, Part
from math import pi,cos,sin,radians,hypot
from pathlib import Path
V=A.Vector
doc=A.openDocument('Vent-V.FCStd')
curb,mount,lid,guard=[doc.getObject(i).Shape for i in ('Curb','InternalMount','Lid','ScreenGuard')]
tip,upper=[doc.getObject(i).Shape for i in ('FairingTip','UpperRing')]
parts=[curb,mount,lid,guard,tip,upper]
def clear(a,b): assert a.common(b).Volume<.003
def screw(x,y,z,length):
    return Part.makeCone(4,2,2,V(x,y,z)).fuse(Part.makeCylinder(2,length-2,V(x,y,z+2)))
hardware=[]
for k in range(8):
    a=k*pi/4
    hardware.append(screw(62.5*cos(a),62.5*sin(a),-10.7,16))
for x,y in [(42.5,0),(-42.5,0),(0,42.5),(0,-42.5),(0,0)]:
    hardware.append(screw(x,y,2.55,16))
    for p in [curb,mount,lid,tip]: clear(Part.makeCylinder(3.8,62.5,V(x,y,-60)),p)
for x in [-52.5,52.5]:
    for y in [-52.5,52.5]:
        hardware.append(screw(x,y,-42,35))
        clear(Part.makeCylinder(3.8,28,V(x,y,-70)),guard)
for i,b in enumerate(hardware):
    for p in parts+hardware[:i]:clear(b,p)
fan=Part.read(str(next(Path('../reference/120mm').glob('*.stp'))))
for angle,offset in [(0,-37),(180,-12)]:
    f=fan.copy();f.rotate(V(),V(1,0,0),angle);f.translate(V(0,0,offset))
    for bolt in hardware:clear(f,bolt)
print('All 17 screws clear housing and purchased fan in both orientations. Five Ø7.6 mm driver envelopes clear to the underside seats.')
def at(r,z,a=pi/8):return V(r*cos(a),r*sin(a),z)
ridges=[Part.makeBox(25,200,7,V(x,-100,0)) for x in (77.5,-102.5)]
# A continuous sleeve around the pilot and 1.5 mm cap over it must be solid.
for idx in range(8):
    x,y=62.5*cos(idx*pi/4),62.5*sin(idx*pi/4)
    ann=Part.makeCylinder(4.5,5.1,V(x,y,1.55)).cut(Part.makeCylinder(2.86,5.1,V(x,y,1.55)))
    cap=Part.makeCylinder(2.85,1.5,V(x,y,6.71))
    assert ann.cut(curb).Volume<.002 and cap.cut(curb).Volume<.002
print('Roof inserts: continuous 1.64 mm wall gauge and 1.5 mm blind-end gauge passed.')
print('Ridge clearance',min(p.distToShape(lid)[0] for p in ridges))
# Faces are surfaces normal or oblique to local flow. Integrate a 90 degree
# sector containing two half ears; our two parallel roof ridges have mirror symmetry.
def measure(a,b):
    seg=Part.makeLine(V(a[0],0,a[1]),V(b[0],0,b[1]))
    face=seg.revolve(V(),V(0,0,1),90)
    for sh in parts+ridges:face=face.cut(sh)
    return face.Area*.04
results=[]
def record(tag,a,b):
    area=measure(a,b);results.append(area)
    print(f'{tag:12} {str(a):22} {str(b):22} {area:.2f} cm2')
for z in [-10,-6,-1,2,4,6,7.5]:
    r=57.5 if z<=-10 else (56 if z<0 else 50)
    record('axial',(0,z),(r,z))
for r in [48.1,49,50,51,52,54,56,58,60,62,64,66,68,69,70,70.9,71.5,72,73.1,76,78,80,82,82.7,83,83.5,84,84.5,85]:
    line=Part.makeLine(at(r,-.01),at(r,40))
    ceiling=lid.common(line).BoundBox.ZMin
    c=curb.common(line)
    floor=c.BoundBox.ZMax if c.Edges else 0
    record('radial',(r,floor),(r,ceiling))
for z in [11.51,12,12.9,13.5,14.5,15.3,15.85]:
    record('turn annulus',(71.9,z),(84,z))
for r,z in [(69,15.6),(71,15.87),(72,15.87)]:
    for delta in [-3,-1,1,3,6]:
        record('crest angle',(r,z),(r+delta,27.5))
# Sample the inclined restriction between the crest and chamfer underside.
for r in [70,71,72]:
    for end in [77,78,79,80,81,82]:
        top=lid.common(Part.makeLine(at(end,0),at(end,40))).BoundBox.ZMin
        record('shoulder',(r,15.87),(end,top))
for delta in [-2,-1,0,1,2]:
    record('exit angle',(84+delta,0),(84,11.5))
# Use the smaller exposed area at the two faces of the mesh.
areas=[measure((0,z),(66.7,z)) for z in (14.249,14.551)]
fraction=(.70/.85)**2
print(f'Mesh gross {min(areas):.2f} cm2; net at {fraction:.4f} open fraction: {min(areas)*fraction:.2f} cm2.')
assert min(areas)*fraction>50
# A straight swept cylinder bounds the entire spike as it is inserted last.
box=tip.optimalBoundingBox(False)
radius=max(abs(box.XMin),abs(box.XMax))+.01
insertion=Part.makeCylinder(radius,75,V(0,0,-61))
for support in [curb,upper,mount]: clear(insertion,support)
print(f'Spike insertion from below: Ø{2*radius:.2f} mm swept clearance gauge passes through the assembled curb.')
# During placement from above, only geometry below z=0 crosses the roof opening.
outside_cut=Part.makeBox(220,220,20,V(-110,-110,-20)).cut(Part.makeCylinder(50,21,V(0,0,-20)))
for p in [curb,upper,lid,tip]+[screw(x,y,2.55,16) for x,y in [(0,0),(42.5,0),(-42.5,0),(0,42.5),(0,-42.5)]]:
    clear(outside_cut,p)
print('Preassembled exterior clears the Ø100 roof opening during vertical placement.')
