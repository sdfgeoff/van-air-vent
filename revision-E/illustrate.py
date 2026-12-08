from math import sin,cos,pi
from pathlib import Path
import FreeCAD as A, Part
from xml.sax.saxutils import escape
doc=A.openDocument(str(Path('Vent-E.FCStd').resolve()))
V=A.Vector
S=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1080" viewBox="0 0 1600 1080"><title>Camper vent concepts and E section</title><rect width="1600" height="1080" fill="#f7f4ea"/>']
def text(x,y,t,size=18,c='#273b38',b=400):S.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" font-weight="{b}" fill="{c}">{escape(t)}</text>')
def line(x,y,X,Y,c='#677e77',dash='none'):S.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{c}" stroke-width="1.4" stroke-dasharray="{dash}"/>')
def circle(x,y,r,c,fill='none',sw=1.8):S.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
def arrow(x,y,X,Y,c):
 line(x,y,X,Y,c);dx=X-x;dy=Y-y;d=(dx*dx+dy*dy)**.5;u,v=dx/d,dy/d
 S.append(f'<path d="M{X-11*u-4*v} {Y-11*v+4*u} L{X} {Y} L{X-11*u+4*v} {Y-11*v-4*u}" fill="none" stroke="{c}" stroke-width="2"/>')
def annot(x,y,X,Y,t):
 line(x,y,X,Y);circle(x,y,2,'#567269','#567269');text(X+4,Y+5,t,16)
text(45,59,'Two fixed cowls for a winter camper',41,b=700)
text(46,99,'Same 140 mm fan, Ø134 mm roof cut and removable cabin screen. The roof cover stays fitted while parked and driving.')
line(45,127,1555,127);line(783,144,783,552,'#bdc5bb')
text(46,171,'A    Round perimeter hood',25,b=700)
text(820,171,'B    Rear inlet with chevrons',25,b=700)
def px(a):return 235+a*.93
def py(a):return 350-a*.93
for r,c,f in [(148,'#57787a','#dbe4de'),(107,'#688983','none'),(104,'#688983','none'),(70,'#946744','#e2b98b'),(67,'#946744','#faf7ed')]:
 circle(px(0),py(0),r*.93,c,f)
for angle in range(0,360,45):
 a=(angle+22.5)*pi/180;circle(px(122*cos(a)),py(122*sin(a)),2.4,'#986946')
text(399,260,'Air can enter from',19);text(399,287,'several directions.',19)
text(399,338,'Shortest print and',17);text(399,363,'easiest pan to clean.',17)
text(399,408,'Crosswind has a short',17);text(399,432,'route to the bed intake.',17)
for a in (-.6,.6):arrow(px(162*cos(a)),py(162*sin(a)),px(117*cos(a)),py(117*sin(a)),'#348171')
# True scale plan with ceiling omitted and blades seen through the cap.
X=lambda y:1011+.99*y
Y=lambda x:349-.99*x
S.append(f'<rect x="{X(-115)}" y="{Y(127)}" width="{294*.99}" height="{254*.99}" rx="17" fill="#dbe4de" stroke="#516f70" stroke-width="2"/>')
for r,c,f in [(88,'#6a8a83','none'),(85.6,'#6a8a83','none'),(70,'#936945','#e2b98b'),(67,'#936945','#faf7ed')]:circle(X(0),Y(0),r*.99,c,f)
for x in range(-110,111,22):
 pts=' '.join(f'{X(y)},{Y(v)}' for v,y in [(x,101),(x+10.5,116),(x-10.5,143),(x,159)])
 S.append(f'<polyline points="{pts}" fill="none" stroke="#446e6b" stroke-width="2.5"/>')
for a in range(8):
 t=(a+.5)*pi/4;circle(X(102*sin(t)),Y(102*cos(t)),2.6,'#986946')
arrow(X(215),Y(0),X(168),Y(0),'#348171')
text(1255,260,'Rear opening keeps',19);text(1255,287,'clear of direct ram air.',19)
text(1255,338,'Vanes turn air sideways.',17);text(1255,362,'Water hitting a vane can',17);text(1255,386,'fall onto the sloping pan.',17)
text(1255,432,'First print for the intake.',17,'#386e61',700)
text(46,535,'Plan views   /   vehicle front at left   /   roofs shown transparent')
line(45,560,1555,560)
text(46,602,'B    Installed fore–aft section',25,b=700)
sh={o.Name:o.Shape for o in doc.Objects};f=Part.read(str(next(Path('../reference').glob('*.stp'))));f.translate(V(0,0,-41));sh['Fan']=f
sh['Skin']=Part.makeBox(320,350,1,V(-160,-145,-1)).cut(Part.makeCylinder(67,4,V(0,0,-2)))
colors={'DrainingPan':'#d5a066','ChevronHood':'#638c8c','FanCarrier':'#93a898','BackingRing':'#8f9f97','ScreenGuard':'#b87750','Skin':'#505f5e','Fan':'#5e696b'}
S.append('<g transform="translate(580 785) scale(4)">')
for n,shape in sh.items():
 for sol in shape.Solids:
  p=[]
  for w in sol.slice(V(1,0,0),.02):
   pts=w.discretize(Deflection=.045)
   if len(pts)>2:p.append('M'+' L'.join(f'{v.y:.3f} {-v.z:.3f}' for v in pts)+' Z')
  if p:S.append(f'<path d="{" ".join(p)}" fill="{colors[n]}" fill-rule="evenodd" stroke="#374e49" stroke-width=".16"/>')
S.append('<rect x="-70" y="15" width="140" height="27" fill="none" stroke="#718984" stroke-width=".34" stroke-dasharray="1.4 1"/>')
S.append('<path d="M184 -7.6 Q175 -7.6 172 -10 Q168 -14 155 -14 H98 Q94 -14 91 -10 Q89 -8.8 84 -8.8 Q79 -8.8 75 -13 Q72 -15 65 -15 H59 Q53 -15 51 -10 V8" fill="none" stroke="#367d64" stroke-width=".65" stroke-dasharray="1.6 1"/><path d="M49 5l2 3 2-3" fill="none" stroke="#367d64" stroke-width=".65"/>')
S.append('</g>')
arrow(580+122*4,785-5.8*4,580+161*4,785-4.2*4,'#387ea0')
text(1050,904,'Intake path (dashed green)',17,'#367d64');text(1050,935,'Water runoff (blue)',17,'#387ea0')
annot(580-113*4,785-10*4,87,663,'Shielded nose')
annot(580-68*4,785-12.7*4,317,650,'Raised dry curb')
annot(580+86*4,785-10.8*4,851,650,'Drip ring')
annot(580+143*4,785-13*4,1088,651,'Vanes shown in section')
annot(580+176*4,785-11.5*4,1336,710,'Rear mouth')
annot(580+124*4,785-4.9*4,1115,826,'Wet floor slopes out')
annot(580,785+44*4,697,962,'Screen and guard')
line(45,997,1555,997);text(46,1037,'CAD dimensions: 254 × 294 mm cap   /   22.5 mm above flat roof   /   45 mm internal guard depth',19)
text(1335,1037,'PROTOTYPE E',17,'#386e61',700)
Path('Concepts-and-section.svg').write_text(''.join(S)+'</svg>')
