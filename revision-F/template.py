from pathlib import Path
s=['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><rect width="210" height="297" fill="white"/><g fill="none" stroke-width=".35">']
# Map vehicle coordinates to a portrait A4. Forward at top.
X,Y=101,112
for w,y,length,r,color in [(145,-102,277,17,'#237475'),(134,-96,265,13,'#ad6947')]:
 s.append(f'<rect x="{X-w/2}" y="{Y+y}" width="{w}" height="{length}" rx="{r}" stroke="{color}"/>')
s.append(f'<circle cx="{X}" cy="{Y}" r="53" stroke="black"/>')
for x,y in [(a*x,b*y) for x,y in [(52,78),(27,89)] for a in (-1,1) for b in (-1,1)]:
 s.append(f'<circle cx="{X+x}" cy="{Y+y}" r="2.75" stroke="black"/>')
s.append('<path d="M 185 95 v100 m-2 0 h4 m-4 -100 h4 M 51 258 h100 m0 -2 v4 m-100 -4 v4" stroke="black"/></g>')
for x,y,t in [(51,254,'100 mm'),(45,53,'FRONT  /  REV F'),(73,110,'Roof opening Ø106'),(72,117,'Roof holes 8 × Ø5.5'),(50,231,'Teal = hood    Copper = pan'),(50,240,'A4 · actual size · verify both rulers'),(50,269,'Fit check only until trialled on scrap.')]:
 s.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="4">{t}</text>')
Path('Fit-template-F.svg').write_text(''.join(s)+'</svg>')
