"""Draw a transverse centre section of the assembled revision W intake."""
from pathlib import Path
import FreeCAD as A
import Part

here = Path(__file__).resolve().parent
doc = A.openDocument(str(here / 'Vent-W.FCStd'))
V = A.Vector
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="675" viewBox="0 0 1100 675"><title>Revision W roof vent intake, centre section</title><rect width="1100" height="675" fill="#fafaf7"/>']
def X(y): return 545 + 4.6*y
def Y(z): return 276 - 4.6*z
def line(x1,y1,x2,y2,col='#435761',w=1.3,dash=''):
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def label(x,y,t,size=17,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="#1d343b">{t}</text>')
def section(shape,col):
    for solid in shape.Solids:
        paths=[]
        for wire in solid.slice(V(1,0,0),0):
            pts=wire.discretize(Deflection=.035)
            if len(pts)>2:
                paths.append('M'+' L'.join(f'{X(p.y):.2f},{Y(p.z):.2f}' for p in pts)+'Z')
        if paths:
            svg.append(f'<path fill="{col}" fill-rule="evenodd" d="{" ".join(paths)}"/>')

label(35,47,'Roof vent intake  /  Revision W',32)
label(36,80,'Vertical section through the fan axis and two lid screws. Dimensions in millimetres.',17)
colors={'Lid':'#40767c','FairingTip':'#61999e','Curb':'#cb975d','UpperRing':'#bb7491','InternalMount':'#819477','ScreenGuard':'#496f60'}
for n,c in colors.items(): section(doc.getObject(n).Shape,c)
fan=Part.read(str(next((here.parent/'reference/120mm').glob('*.stp'))))
fan.translate(V(0,0,-37))
section(fan,'#525e66')
for sign in [-1,1]:
    for lo,hi in [(2.25,40.25),(44.75,70.45)]:
        line(X(sign*lo),Y(14.40),X(sign*hi),Y(14.40),'#a63531',2,'4 2')
    pts=[(50,-.5),(77.5,-.5),(77.5,6.5),(98,6.5)]
    for a,b in zip(pts,pts[1:]):line(X(sign*a[0]),Y(a[1]),X(sign*b[0]),Y(b[1]),'#899296',4.6)
for y,z,mouth in [(0,2.55,14.55),(-42.5,2.55,14.55),(42.5,2.55,14.55),(-62.5,-10.7,1.5),(62.5,-10.7,1.5)]:
    section(Part.makeCylinder(2.85,4,V(0,y,mouth)).cut(Part.makeCylinder(2,4,V(0,y,mouth))),'#b28b31')
    section(Part.makeCone(4,2,2,V(0,y,z)).fuse(Part.makeCylinder(2,14,V(0,y,z+2))),'#353c48')
for z1,z2,txt in [(30,0,'30'),(0,-42,'42')]:
    x=1020
    line(x,Y(z1),x,Y(z2))
    for z in (z1,z2):line(x-5,Y(z),x+5,Y(z))
    label(x+10,(Y(z1)+Y(z2))/2+6,txt)
line(X(-85.4),111,X(85.4),111)
for sign in [-1,1]:line(X(sign*85.4),106,X(sign*85.4),116)
label(545,105,'Ø170.8 lid',15,'middle')
for i,(name,col) in enumerate([('Lid',colors['Lid']),('Central spike',colors['FairingTip']),('Curb',colors['Curb']),('Retaining ring',colors['UpperRing']),('Internal mount',colors['InternalMount']),('120 mm fan','#525e66'),('Flush guard',colors['ScreenGuard']),('Screen (dashed)','#a63531')]):
    x=37+(i%4)*265; y=522+(i//4)*33
    line(x,y-5,x+25,y-5,col,3 if i==7 else 9,'4 2' if i==7 else '')
    label(x+35,y,name)
label(37,612,'Ø100 roof opening. Heights are measured from the top of the flat roof sheet.')
label(37,642,'The four fan-corner screws lie outside this section. Roof ridges are shown schematically.')
(here/'Section-W.svg').write_text('\n'.join(svg+['</svg>']))
