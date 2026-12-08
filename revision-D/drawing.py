from pathlib import Path
from math import sin,cos,pi
from xml.sax.saxutils import escape
import FreeCAD as A,Part
V=A.Vector
doc=A.openDocument(str(Path('Vent-D.FCStd').resolve()))
parts={o.Name:o.Shape for o in doc.Objects}
fan=Part.read(str(next(Path('../reference').glob('*.stp'))))
fan.rotate(V(),V(1,0,0),180);fan.translate(V(0,0,-16))
def ring(ro,ri,z,h):return Part.makeCylinder(ro,h,V(0,0,z)).cut(Part.makeCylinder(ri,h,V(0,0,z)))
parts.update(Fan=fan,Roof=ring(166,67,-1,1),Bedding=ring(136,68,0,1.5),Seal=ring(65.9,63.15,8.5,1),Mesh=Part.makeCylinder(67.7,.3,V(0,0,-42.45)))
colors=dict(FixedHood='#638c8c',RainTray='#d5a066',FanCarrier='#98aa99',Roof='#6c7480',Bedding='#695943',BackingRing='#91a39c',Fan='#666e70',ScreenGuard='#b87750',TravelBlank='#c67f5d',Seal='#285d49',Mesh='#64767a')
paths={}
for n,s in parts.items():
    bodies=[]
    for solid in s.Solids:
        data=[]
        for w in solid.slice(V(1,0,0),.001):
            pts=w.discretize(Deflection=.025)
            if len(pts)>2:data.append('M'+' L'.join(f'{p.y:.3f} {-p.z:.3f}' for p in pts)+' Z')
        if data:bodies.append(f'<path d="{" ".join(data)}" fill="{colors[n]}" fill-rule="evenodd" stroke="#283a38" stroke-width=".18"/>')
    paths[n]=''.join(bodies)
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000"><title>Vent D • roof installation sections</title><rect width="1600" height="1000" fill="#f8f5eb"/>']
def text(x,y,t,size=18,c='#273b38',b=400):out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" font-weight="{b}" fill="{c}">{escape(t)}</text>')
def line(x,y,X,Y,c='#5e736d',dash='none'):out.append(f'<path d="M{x} {y}L{X} {Y}" fill="none" stroke="{c}" stroke-width="1.4" stroke-dasharray="{dash}"/>')
def circle(x,y,r,c,fill='none'):out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="1.4"/>')
def dim(x,X,y,label):
 line(x,y,X,y);line(x,y-6,x,y+6);line(X,y-6,X,y+6);text((x+X)/2-len(label)*3.9,y-9,label,16)
def label(x,y,X,Y,t):
 line(x,y,X,Y);circle(x,y,2,'#516c64','#516c64');text(X+4,Y+4,t,16)
fixed=['Roof','Bedding','BackingRing','RainTray','FixedHood']
def geo(ns):return ''.join(paths[n] for n in ns)
text(48,55,'140 mm roof exhaust',37,b=700);text(48,93,'Fixed hood   /   installed cross-sections   /   dimensions in millimetres')
text(1220,58,'VENT   D     •     01 / 01',22,b=700);line(48,115,1552,115)
for row,base,title,names in [(0,325,'01    VENTILATING',['FanCarrier','Fan','Mesh','ScreenGuard']),(1,671,'02    SEALED FOR TRAVEL',['TravelBlank','Seal'])]:
 text(48,160+row*350,title,20,'#846041',700)
 out.append(f'<g transform="translate(510 {base}) scale(2.65)">{geo(fixed+names)}</g>')
 if not row:
    dim(510-148*2.65,510+148*2.65,218,'Ø296 hood')
    label(510+105*2.65,base-10.6*2.65,846,246,'Baffle')
    label(510-135*2.65,base-15*2.65,67,244,'Nose shield')
    label(510+59*2.65,base+26*2.65,748,412,'Purchased fan')
    label(510-40*2.65,base+44*2.65,318,467,'Guard and flyscreen')
 else:
    dim(510-67*2.65,510+67*2.65,795,'Ø134 roof opening')
    label(521,base-15*2.65,570,566,'Domed blank')
    label(510+94*2.65,base-4.4*2.65,818,594,'Drain tray')
    label(510+95*2.65,base+5*2.65,815,727,'Backing ring')
line(991,134,991,875,'#c3cabc');text(1030,161,'03    CURB SEAL',20,'#846041',700)
out.append('<defs><clipPath id="zoom"><rect x="1030" y="187" width="495" height="206"/></clipPath></defs><g clip-path="url(#zoom)"><svg x="1030" y="187" width="495" height="206" viewBox="57 -18 21 13" preserveAspectRatio="xMidYMid meet">'+geo(['RainTray','TravelBlank','Seal'])+'</svg></g>')
text(1030,421,'Green gasket sits on the plug shoulder.',18);text(1030,452,'1.5 mm free thickness; 1.0 mm clamped.',17)
text(1030,530,'04    MOUNTING PLAN',20,'#846041',700)
cx,cy,k=1152,683,.72
for r,c in [(148,'#7f9390'),(122,'#abb9b1'),(67,'#293e39')]:circle(cx,cy,k*r,c)
for i in range(8):
 a=(i+.5)*pi/4;circle(cx+122*k*cos(a),cy+122*k*sin(a),2.75*k,'#293e39','#293e39')
line(cx-117,cy,cx+117,cy,'#9cac9f','5 4');line(cx,cy-117,cx,cy+117,'#9cac9f','5 4')
text(1280,638,'8 × Ø5.5 roof holes',18);text(1280,669,'Ø244 pitch circle',18);text(1280,713,'Hood height 22',18);text(1280,744,'Guard depth 45',18)
text(48,850,'Front at left. Both main views use the same scale. Roof skin 1.0 mm; compressed bedding 1.5 mm.',17)
line(48,885,1552,885)
text(48,930,'SECTION THROUGH FAN AXIS',18,'#42645c',700);text(48,965,'The mounting bolts and cassette thumb screws lie outside this section plane.',17)
text(1150,936,'FLAT-ROOF PROTOTYPE',18,'#42645c',700)
out.append('</svg>');Path('Vent-D-sections.svg').write_text(''.join(out))
