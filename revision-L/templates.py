from pathlib import Path
from math import sin,cos,tau
for mesh in [False,True]:
    name='Screen-L' if mesh else 'Fit-L'
    title='Mosquito mesh cutting pattern' if mesh else 'Roof drilling and fit template'
    notes=(['Mesh Ø138 · centre screw Ø3.5','Eight Ø7.2 stop holes on Ø125 pitch circle.','Clamp the intact mesh between the two fairing halves.'] if mesh else ['Roof cut Ø100 · eight Ø5 roof holes on Ø125 PCD','Teal lid Ø145 · ochre curb Ø140. Orientation shown at 0°.','Verify against the printed curb before transferring to the roof.'])
    outline=('<circle r="69" stroke="#347177"/>' if mesh else '<circle r="72.5" stroke="#347177"/><circle r="70" stroke="#b88046"/>')
    holes=''.join(f'<circle cx="{62.5*cos(i*tau/8):.6f}" cy="{62.5*sin(i*tau/8):.6f}" r="{3.6 if mesh else 2.5}"/>' for i in range(8))
    labels=''.join(f'<text x="23" y="{241+i*9}">{v}</text>' for i,v in enumerate(notes))
    Path(name+'.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><g font-family="sans-serif" fill="#274642"><text x="23" y="30" font-size="7">L / {title}</text><text x="23" y="41" font-size="4">Print A4 actual size. Verify both 100 mm rulers.</text></g><g transform="translate(100 134)" fill="none" stroke-width=".4">{outline}<g stroke="black"><circle r="{1.75 if mesh else 50}"/>{holes}</g></g><path fill="none" stroke="#333" stroke-width=".4" d="M50 227h100 m0 -2v4 m-100 -4v4 M184 84v100 m-2 0h4 m-4 -100h4"/><g font-family="sans-serif" font-size="4" fill="#274642">{labels}</g></svg>''')
