from pathlib import Path
import FreeCAD as A, Part
doc=A.openDocument(str(Path('Vent-F.FCStd').resolve()))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="490" viewBox="0 0 1000 490"><rect width="1000" height="490" fill="#faf8f2"/>']
def label(x,y,t,size=19):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif" fill="#263d40">{t}</text>')
label(35,52,'F  /  Narrow-valley roof vent',34)
label(35,89,'Longitudinal centre section   ·   front at left, rear mouth at right')
def section(shape,color):
 paths=[]
 for wire in shape.slice(A.Vector(1,0,0),0):
  pts=wire.discretize(Deflection=.12)
  if len(pts)>2:
   paths.append('M'+' L'.join(f'{380+3*p.y:.2f} {230-3*p.z:.2f}' for p in pts)+' Z')
 s.append('<path fill-rule="evenodd" fill="'+color+'" d="'+' '.join(paths)+'"/>')
for name,color in [('DrainingPan','#c38d54'),('BackingRing','#527479'),('FanCarrier','#8eaa95'),('ScreenGuard','#ad6c4c'),('ChevronHood','#376c72')]:
 section(doc.getObject(name).Shape,color)
fan=Part.read(str(next(Path('../reference').glob('*.stp'))));fan.translate(A.Vector(0,0,-41));section(fan,'#787e7b')
s.append('<path stroke="#777" stroke-width="3" d="M40 231.5H221 M539 231.5H950"/>')
label(38,412,'Teal hood  ·  ochre draining pan  ·  grey fan in removable cabin cassette')
label(38,454,'145 mm wide × 277 mm long   /   Ø106 mm opening   /   22.5 mm above flat roof skin')
Path('Section-F.svg').write_text(''.join(s)+'</svg>')
