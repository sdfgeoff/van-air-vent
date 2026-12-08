from pathlib import Path
import FreeCAD as A, Part
doc=A.openDocument(str(Path('Vent-N.FCStd').resolve()))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="490" viewBox="0 0 1000 490"><rect width="1000" height="490" fill="#faf8f2"/>']
def label(x,y,t,size=19):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif" fill="#263d40">{t}</text>')
label(35,52,'N  /  Circular roof vent',34)
label(35,75,'Section through opposite mounting feet   ·   intake and drain open around the perimeter')
def section(shape,color):
 paths=[]
 shape=shape.copy(); shape.rotate(A.Vector(),A.Vector(0,0,1),0)
 for wire in shape.slice(A.Vector(1,0,0),0):
  pts=wire.discretize(Deflection=.12)
  if len(pts)>2:
   paths.append('M'+' L'.join(f'{500+4.7*p.y:.2f} {230-4.7*p.z:.2f}' for p in pts)+' Z')
 s.append('<path fill-rule="evenodd" fill="'+color+'" d="'+' '.join(paths)+'"/>')
for name,color in [('Curb','#c38d54'),('InternalMount','#527479'),('Lid','#376c72'),('FairingTip','#5a8e90')]:
 section(doc.getObject(name).Shape,color)
fan=Part.read(str(next(Path('../reference').glob('*.stp'))));fan.translate(A.Vector(0,0,-37));section(fan,'#787e7b')
s.append('<path stroke="#777" stroke-width="3" d="M40 232.4H265 M735 232.4H950"/>')
s.append('<path stroke="#777" fill="#bbc4c3" d="M44 231H136V197.1H44Z M864 197.1H956V231H864Z"/>')
# Fine screen represented by a line at its installed mid-plane.
s.append('<path stroke="#b24938" stroke-width="1.8" stroke-dasharray="3 2" d="M178 166.4H491 M509 166.4H822"/>')
label(38,442,'Teal lid   ·   red screen · ochre curb   ·   green internal mount   ·   grey purchased fan')
label(38,475,'Ø180 mm lid   /   Ø100 mm roof cut · Ø96 mm throat   /   29 mm above flat roof skin')
Path('Section-N.svg').write_text(''.join(s)+'</svg>')
