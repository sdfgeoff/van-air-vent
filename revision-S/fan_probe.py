import FreeCAD as A,Part,glob
f=Part.read(glob.glob('../reference/120mm/*.stp')[0])
for z in [0.3,3,6,10,16,20,24]:
 print('z',z)
 for i in [0,1]:
    w=f.Solids[i].slice(A.Vector(0,0,1),z)
    print(i,[(round(l.BoundBox.XLength,1),round(l.BoundBox.YLength,1),round(l.Length,1)) for l in w if l.Length>50][:24])
