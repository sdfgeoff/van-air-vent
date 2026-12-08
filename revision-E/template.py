from pathlib import Path
from math import pi,cos,sin
t='''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><title>Vent E full scale half-template</title>
<g fill="none" stroke="black" stroke-width=".22">
<path d="M24 81.5a67 67 0 0 1 0 134"/>
<path d="M24 23V274" stroke-dasharray="2 2"/>
<path d="M19 45h10m-5-5v10m-5 202h10m-5-5v10M19 148.5h10"/>
'''
for i in range(8):
 a=pi/8+i*pi/4
 if cos(a)<0:continue
 x,y=24+102*cos(a),148.5+102*sin(a)
 t+=f'<circle cx="{x}" cy="{y}" r="2.75"/><path d="M{x-4} {y}h8m-4 -4v8"/>'
t+='''<path d="M58 267h100m-100-2v4m100-4v4M182 92v100m-2-100h4m-4 100h4"/></g>
<g font-family="DejaVu Sans,sans-serif" fill="#203635">
<text x="42" y="14" font-size="6">E   /   Roof drilling template</text>
<text x="45" y="23" font-size="3.7">A4 at 100%. Check both 100 mm rules.</text>
<text x="31" y="145" font-size="4">Air opening Ø134</text>
<text x="31" y="155" font-size="3.5">Eight holes Ø5.5</text><text x="31" y="161" font-size="3.5">Pitch circle Ø204</text>
<text x="42" y="277" font-size="3.5">Print twice. Trim to the dashed centreline and rotate one half</text>
<text x="42" y="283" font-size="3.5">180° around the centre mark. Align the crosses and check fit</text>
<text x="42" y="289" font-size="3.5">against the printed tray before transferring to a test panel.</text></g></svg>'''
Path('Drill-template.svg').write_text(t)
