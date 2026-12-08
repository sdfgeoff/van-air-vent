"""Export cross-section and representative print samples from the design solids."""
from pathlib import Path
import FreeCAD as A,Part,MeshPart
V=A.Vector
d=A.openDocument('Vent-U.FCStd'); rows=[]
def section(shape,color):
    paths=[]
    for w in shape.slice(V(1,0,0),0):
        pts=w.discretize(Deflection=.055)
        if len(pts)>2:paths.append('M'+' L'.join(f'{550+p.y*5.3:.2f},{238-p.z*5.3:.2f}' for p in pts)+'Z')
    rows.append(f'<path fill="{color}" fill-rule="evenodd" d="{" ".join(paths)}"/>')
def note(x,y,t,size=17):
    rows.append(f'<text x="{x}" y="{y}" fill="#234146" font-family="DejaVu Sans,sans-serif" font-size="{size}">{t}</text>')
rows.append('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="650"><rect width="1100" height="650" fill="#faf9f4"/>')
note(34,45,'Revision U   /   Intake vent with bonded curb screen',29)
for n,col in [('InternalMount','#698485'),('Curb','#ca945b'),('Lid','#468682'),('ScreenGuard','#557480'),('FairingTip','#537f80'),('LowerRing','#995c78'),('UpperRing','#ba7992')]:section(d.getObject(n).Shape,col)
fan=Part.read(str(next(Path('../reference/120mm').glob('*.stp'))))
fan.translate(V(0,0,-37));section(fan,'#8b918d')
def screw(y,z):
    return Part.makeCone(4,2,2,V(0,y,z)).fuse(Part.makeCylinder(2,14,V(0,y,z+2)))
for y,z,mouth in [(42.5,2.55,14.55),(-42.5,2.55,14.55),(0,2.55,14.55),(62.5,-10.7,1.5),(-62.5,-10.7,1.5)]:
    section(Part.makeCylinder(2.85,4,V(0,y,mouth)).cut(Part.makeCylinder(2,4,V(0,y,mouth))),'#c6a13e')
    section(screw(y,z),'#475460')
for sign in [-1,1]:
    def x(r):return 550+sign*r*5.3
    rows.append(f'<path stroke="#777" fill="none" stroke-width="4" d="M{x(50)} 240.6H{x(77.5)}V203.55H{x(98)}"/>')
    rows.append(f'<path fill="none" stroke="#d76719" stroke-width="2" d="M{x(72)} 153.9 L{x(84)} 177.05 H{x(72)}"/>')
for sign in [-1,1]:
    for a,b in [(2.25,40.25),(44.75,70.45)]:
        rows.append(f'<path stroke="#aa4539" stroke-width="1.5" stroke-dasharray="3 2" d="M{550+sign*a*5.3} 161.7H{550+sign*b*5.3}"/>')
note(34,547,'Pink carrier rings sandwich the red mesh. Five M4 screws pass through plain holes; light teal is the removable tip.')
note(34,582,'Orange sightline 20°   ·   Ø170.8 lid   ·   30 mm installed height   ·   Ø100 roof cut   ·   7 mm ridges')
note(34,617,'The four lid screws are accessible from below after removing the guard and fan. Roof-clamp screws stay fitted.')
Path('Section-U.svg').write_text(''.join(rows)+'</svg>')
fit=Path('fit-sample');fit.mkdir(exist_ok=True)
for n in ['Curb','Lid']:
    sample=d.getObject(n).Shape.common(Part.makeBox(40,25,33,V(33,-12.5,0)))
    assert sample.isValid() and len(sample.Solids)==1
    if n=='Lid':sample.rotate(V(),V(1,0,0),180)
    sample.translate(V(-sample.BoundBox.XMin,-sample.BoundBox.YMin,-sample.BoundBox.ZMin))
    m=MeshPart.meshFromShape(Shape=sample,LinearDeflection=.05,AngularDeflection=.12,Relative=False)
    assert m.isSolid();m.write(str(fit/(n+'.stl')))

for name in ['LowerRing','UpperRing','Curb']:
    sh=d.getObject(name).Shape.common(Part.makeBox(13,30,30,V(61,-15,0)))
    sh.translate(V(-sh.BoundBox.XMin,-sh.BoundBox.YMin,-sh.BoundBox.ZMin))
    m=MeshPart.meshFromShape(Shape=sh,LinearDeflection=.04,AngularDeflection=.1,Relative=False)
    assert sh.isValid() and len(sh.Solids)==1 and m.isSolid()
    m.write(str(fit/('BondTrial-'+name+'.stl')))
