"""Section the actual CAD through the axis of a perimeter screw."""
from pathlib import Path
import FreeCAD as A, Part, MeshPart
V=A.Vector
drawing=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="540" viewBox="0 0 1040 540"><rect width="1040" height="540" fill="#faf7ef"/>']
def label(x,y,t,size=19):
    drawing.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="#274542">{t}</text>')
label(28,40,'Lid support at the mesh joint',29)
for index,rev in enumerate(['M','N']):
    doc=A.openDocument(str(Path(f'../revision-{rev}/Vent-{rev}.FCStd').resolve()))
    cx=255+index*515
    label(cx-205,83,rev+('  /  Previous support' if index==0 else '  /  Matched, rounded support'),23)
    def xy(y,z):return f'{cx+y*13:.2f},{495-z*13:.2f}'
    for name,col in [('Curb','#c38d54'),('Lid','#376c72')]:
        sh=doc.getObject(name).Shape
        clipped=sh.common(Part.makeBox(20,31,31,V(55,-15.5,0)))
        paths=[]
        for w in clipped.slice(V(1,0,0),62.5):
            pts=w.discretize(Deflection=.012)
            paths.append('M'+' L'.join(xy(p.y,p.z) for p in pts)+' Z')
        drawing.append(f'<path fill-rule="evenodd" fill="{col}" d="'+' '.join(paths)+'"/>')
    drawing.append(f'<path d="M{xy(-14,13.525)} L{xy(-3.6,13.525)} M{xy(3.6,13.525)} L{xy(14,13.525)}" stroke="#973932" stroke-dasharray="4 3"/>')
    widths=[]
    for name,z in [('Curb',13.398),('Lid',13.652)]:
        hit=doc.getObject(name).Shape.common(Part.makeLine(V(62.5,-12,z),V(62.5,12,z)))
        widths.append(hit.BoundBox.YLength)
    print(rev,'edge step each side at screw axis:',round(abs(widths[0]-widths[1])/2,4),'mm')
    if rev=='N':
        fit=Path('fit-sample');fit.mkdir(exist_ok=True)
        for name in ['Curb','Lid']:
            sh=doc.getObject(name).Shape.common(Part.makeBox(27,25,34,V(48,-12.5,0)))
            assert sh.isValid() and len(sh.Solids)==1
            if name=='Lid': sh.rotate(V(),V(1,0,0),180)
            sh.translate(V(-sh.BoundBox.XMin,-sh.BoundBox.YMin,-sh.BoundBox.ZMin))
            m=MeshPart.meshFromShape(Shape=sh,LinearDeflection=.05,AngularDeflection=.12,Relative=False)
            assert m.isSolid()
            m.write(str(fit/(name+'.stl')))
    A.closeDocument(doc.Name)
label(28,523,'Section through screw axis. Dashed line: 0.25 mm screen. Fastener and insert omitted.',18)
Path('Support-detail.svg').write_text(''.join(drawing)+'</svg>')
