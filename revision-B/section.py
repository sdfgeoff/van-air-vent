from math import sin,cos,radians
from pathlib import Path
from html import escape
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="850" viewBox="0 0 1300 850"><title>Revision B, fore-aft operating section</title><rect width="1300" height="850" fill="#f6f2e8"/>']
def text(x,y,t,size=17,bold=False):
 s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="#233a37">{escape(t)}</text>')
def path(points,fill,stroke='#283c39',w=1):
 pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
 s.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
text(50,52,'Roof exhaust    /    B',34,True)
text(50,86,'Fore–aft operating section   •   vehicle nose to the left   •   heights in mm from the outside roof skin')
for angle,base,title,maxh in [(1.4,256,'01    PARKED',24.32),(0,580,'02    CLOSED',17.50)]:
 def xy(y,z):return 631+3*y,base-3.15*z
 def draw(p,col):path([xy(y,z) for y,z in p],col)
 def block(y,z,Y,Z,col):draw([(y,z),(Y,z),(Y,Z),(y,Z)],col)
 def lidpoly(p):
  a=radians(angle)
  draw([(-131+(y+131)*cos(a)-(z-12)*sin(a),12+(y+131)*sin(a)+(z-12)*cos(a)) for y,z in p],'#548385')
 text(50,base-115,title,21,True)
 text(820,base-112,('Open envelope   24.32 mm' if angle else 'Closed envelope   17.50 mm'),19,True)
 for sign in [-1,1]:
  def mir(p):return [(sign*y,z) for y,z in p]
  draw(mir([(103,-1),(171,-1),(171,0),(103,0)]),'#637674')
  draw(mir([(103,-6),(134,-6),(134,-1),(103,-1)]),'#8b9c93')
  draw(mir([(67,7.5),(99.7,7.5),(101,1.5),(143,1.5),(143,4.2),(109,6.1),(109,13),(103,13),(103,11),(67,11)]),'#ce9a64')
  block(sign*103,13,sign*109,15 if angle else 14.5,'#395e49')
  lidpoly(mir([(145.4,7.5),(148,7.5),(148,14.5),(145.4,14.5)]))
  lidpoly(mir([(114.5,7.5),(117,7.5),(117,14.5),(114.5,14.5)]))
 block(-142,4.2,-140,13,'#ce9a64')
 lidpoly([(-148,14.5),(148,14.5),(148,17.5),(-148,17.5)])
 lidpoly([(78,14.5),(90,14.5),(90,-40),(78,-40)])
 block(-70,-19.5,70,7.5,'#4e595b')
 block(-66,-22.5,66,-19.5,'#c27a51')
 text(515,base+20,'140 mm fan',16,True)
 # contrasting name on dark fan
 s[-1]=s[-1].replace('#233a37','#ffffff')
 px,py=xy(-131,12);s.append(f'<circle cx="{px}" cy="{py}" r="8" fill="#d3b09a" stroke="#35403b"/>')
 px,py=xy(84,-27);s.append(f'<circle cx="{px}" cy="{py}" r="5" fill="#f5deb7" stroke="#35403b"/>')
 text(900,base+105,'Cabin tab and index pin',15)
 s.append(f'<path d="M890 {base+99} L{px+6} {py+2}" fill="none" stroke="#995b45"/>')
s.append('<path d="M50 742h1200" stroke="#bcc7bb"/>')
text(50,779,'The lid seals on the raised curb. The wet tray drains outside that seal in either position.',20,True)
text(50,811,'Schematic through the fan and tab; keeper cheeks, ribs and roof fasteners omitted for clarity. The CAD files contain the full geometry.',15)
Path('Operating-section.svg').write_text(''.join(s)+'</svg>')
