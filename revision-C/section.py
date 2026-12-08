from math import sin,cos,radians
from pathlib import Path
from html import escape
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="850" viewBox="0 0 1300 850"><title>Revision C, fore-aft operating section</title><rect width="1300" height="850" fill="#f6f2e8"/>']
def text(x,y,t,size=17,bold=False):
 s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="#233a37">{escape(t)}</text>')
def path(points,fill,stroke='#283c39',w=1):
 pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
 s.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
text(50,52,'Ø134 mm roof opening    /    C',34,True)
text(50,86,'Fore–aft operating section   •   vehicle nose to the left   •   heights in mm from the outside roof skin')
for angle,base,title,maxh in [(1.4,239,'01    PARKED',24.32),(0,575,'02    CLOSED',17.50)]:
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
  draw(mir([(67,-1),(171,-1),(171,0),(67,0)]),'#637674')
  draw(mir([(67,-9),(106,-9),(106,-1),(67,-1)]),'#8b9c93')
  draw(mir([(67,1.5),(143,1.5),(143,4.2),(109,6.1),(109,13),(103,13),(103,6.7),(67,5.7)]),'#ce9a64')
  block(sign*103,13,sign*109,15 if angle else 14.5,'#395e49')
  lidpoly(mir([(145.4,7.5),(148,7.5),(148,14.5),(145.4,14.5)]))
  lidpoly(mir([(114.5,7.5),(117,7.5),(117,14.5),(114.5,14.5)]))
 for lo,hi in [(-105,-87),(47,53),(66,105)]:block(lo,-15,hi,-11,'#78958e')
 for lo,hi in [(-105,-92),(92,105)]:block(lo,-11,hi,-9,'#78958e')
 block(-142,4.2,-140,13,'#ce9a64')
 lidpoly([(-148,14.5),(148,14.5),(148,17.5),(-148,17.5)])
 lidpoly([(55,14.5),(63,14.5),(63,-53),(55,-53)])
 block(-90,-42,50,-15,'#4e595b')
 block(-86,-45,46,-42,'#c27a51')
 text(505,base+95,'140 mm fan',16,True)
 # contrasting name on dark fan
 s[-1]=s[-1].replace('#233a37','#ffffff')
 px,py=xy(-131,12);s.append(f'<circle cx="{px}" cy="{py}" r="8" fill="#d3b09a" stroke="#35403b"/>')
 px,py=xy(59,-43);s.append(f'<circle cx="{px}" cy="{py}" r="5" fill="#f5deb7" stroke="#35403b"/>')
 text(900,base+105,'Cabin tab and index pin',15)
 s.append(f'<path d="M890 {base+99} L{px+6} {py+2}" fill="none" stroke="#995b45"/>')
s.append('<path d="M50 762h1200" stroke="#bcc7bb"/>')
text(50,790,'One Ø134 mm cut. The fan sits 20 mm forward, leaving the rear of the opening free for the operating tab.',20,True)
text(50,822,'Schematic through the fan and tab; keeper cheeks, ribs and roof fasteners omitted for clarity. The CAD files contain the full geometry.',15)
Path('Operating-section.svg').write_text(''.join(s)+'</svg>')
