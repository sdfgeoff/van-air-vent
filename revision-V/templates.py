from pathlib import Path
from math import sin,cos,tau
for mesh in [False,True]:
    name='Screen-V' if mesh else 'Fit-V'
    title='Mosquito mesh cutting pattern' if mesh else 'Roof drilling and fit template'
    notes=(['Cut a plain Ø140.9 mm disc from 30-mesh 304 stainless.','Punch five Ø4.5 holes: centre and four on Ø85 PCD.','Bond the mesh to the curb beneath the retaining ring.'] if mesh else ['Roof cut Ø100 · eight Ø5 roof holes on Ø125 PCD','Teal lid Ø170.8 · ochre curb Ø146. Orientation shown at 0°.','Verify against the printed curb before transferring to the roof.'])
    outline=('<circle r="70.45" stroke="#347177"/>' if mesh else '<circle r="85.4" stroke="#347177"/><circle r="73" stroke="#b88046"/>')
    n=4 if mesh else 8; pitch=42.5 if mesh else 62.5
    holes=''.join(f'<circle cx="{pitch*cos(i*tau/n):.6f}" cy="{pitch*sin(i*tau/n):.6f}" r="{2.25 if mesh else 2.5}"/>' for i in range(n))
    if mesh: holes+='<circle r="2.25"/>'
    labels=''.join(f'<text x="23" y="{241+i*9}">{v}</text>' for i,v in enumerate(notes))
    Path(name+'.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><g font-family="sans-serif" fill="#274642"><text x="23" y="30" font-size="7">V / {title}</text><text x="23" y="41" font-size="4">Print A4 actual size. Verify both 100 mm rulers.</text></g><g transform="translate(100 134)" fill="none" stroke-width=".4">{outline}<g stroke="black">{chr(60)+'circle r="50"/>' if not mesh else ''}{holes}</g></g><path fill="none" stroke="#333" stroke-width=".4" d="M50 227h100 m0 -2v4 m-100 -4v4 M184 84v100 m-2 0h4 m-4 -100h4"/><g font-family="sans-serif" font-size="4" fill="#274642">{labels}</g></svg>''')
