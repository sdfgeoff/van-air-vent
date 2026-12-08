from pathlib import Path
p=Path('build.py');s=p.read_text().replace('Part.makeBox(134,134,5,V(-67,-67,-46))','Part.makeBox(142,142,5,V(-71,-71,-46))').replace('guard=guard.makeFillet(8,','guard=guard.makeFillet(9,')
idx=s.index('parts={')
s=s[:idx]+'''# The perimeter mates to the cabin mount so bugs cannot go around the grille
# through the fan corners. Allow 1 mm compressed gasket and a sealable cable slot.
def rounded_square(width,radius,z,height):
    body=Part.makeBox(width,width,height,V(-width/2,-width/2,z))
    return body.makeFillet(radius,[e for e in body.Edges if e.BoundBox.ZLength>height-.01])
skirt=rounded_square(142,9,-41.4,29.4).cut(rounded_square(136,6,-41.5,30))
skirt=skirt.cut(Part.makeBox(8,8,7,V(66,-4,-18)))
guard=guard.fuse(skirt)
'''+s[idx:];p.write_text(s)
