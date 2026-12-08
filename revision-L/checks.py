import FreeCAD as A, Part
from math import cos,sin,tau
d=A.openDocument('Vent-L.FCStd')
parts=[d.getObject(s).Shape for s in ('Curb','InternalMount','Lid','FairingTip')]
for r,lo,hi in [(51.01,13.4,21.7),(52.5,13.4,21.7),(53.69,13.4,21.7)]+[(v,1.51,15) for v in (69.7,69.75,69.8,69.85,69.9,69.95,69.99)]:
 f=Part.makeCylinder(r,hi-lo,A.Vector(0,0,lo),A.Vector(0,0,1),45).Faces[0]
 for p in parts:f=f.cut(p)
 print(round(r,2),round(f.Area*8/100,2),'cm2')
for i in range(8):
 x,y=62.5*cos(tau*i/8),62.5*sin(tau*i/8)
 for n,z,h,r in [(0,1.51,5.18,2.849),(0,9.16,4.48,1.999),(1,-11,10,2),(2,13.66,11,1.6)]:
  assert parts[n].common(Part.makeCylinder(r,h,A.Vector(x,y,z))).Volume<.001
for n,z,h,r in [(3,-5,18.4,1.6),(2,13.65,4.48,1.999)]:
 assert parts[n].common(Part.makeCylinder(r,h,A.Vector(0,0,z))).Volume<.001
print('Fastener paths checked')
