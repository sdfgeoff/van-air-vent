"""Export the W intake assembly as an animated, self-contained metric glTF."""
from pathlib import Path
import json
import math
import struct
import numpy as np
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkFiltersCore import vtkQuadricDecimation, vtkPolyDataNormals
from vtkmodules.util.numpy_support import vtk_to_numpy

here = Path(__file__).resolve().parent
visual = here.parent / 'revision-V' / 'visual'
doc = dict(asset=dict(version='2.0', generator='Revision W assembly exporter'),
           scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[],
           bufferViews=[], accessors=[], animations=[])
clip = dict(name='Assemble intake · bench to roof', samplers=[], channels=[])
doc['animations'].append(clip)
data = bytearray()

def accessor(values, kind, component=5126):
    a = np.asarray(values, dtype='<f4' if component == 5126 else '<u4')
    data.extend(bytes(-len(data) % 4))
    index = len(doc['bufferViews'])
    doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes))
    data.extend(a.tobytes())
    doc['accessors'].append(dict(bufferView=index, componentType=component,
        count=len(a), type=kind, min=a.min(axis=0).reshape(-1).tolist(),
        max=a.max(axis=0).reshape(-1).tolist()))
    return len(doc['accessors']) - 1

def screen():
    # Strand spacing is exaggerated for readability at phone resolution.
    pts, tri = [], []
    for axis in range(2):
        for u in range(-70,71,2):
            edge=math.sqrt(70.45**2-(abs(u)+.16)**2)
            spans=[(-edge,edge)]
            for cx,cy in [(0,0),(42.5,0),(-42.5,0),(0,42.5),(0,-42.5)]:
                if axis: cx,cy=cy,cx
                d=max(0,abs(cy-u)-.16)
                if d>=2.25: continue
                v=math.sqrt(2.25**2-d*d)
                spans=[(s,t) for a,b in spans for s,t in [(a,min(b,cx-v)),(max(a,cx+v),b)] if t>s]
            for a,b in spans:
                j=len(pts)
                for x,y in [(a,u-.16),(b,u-.16),(b,u+.16),(a,u+.16)]:
                    pts.append((y if axis else x,x if axis else y,14.32+.15*axis))
                tri.extend((j,j+1,j+2,j,j+2,j+3))
    return np.array(pts), np.tile([0,0,1],(len(pts),1)), tri

def geometry(name):
    if name=='ScreenEnvelope': return screen()
    w=name in ('InternalMount','ScreenGuard')
    reader=vtkSTLReader()
    reader.SetFileName(str(here/(name+'-W.stl') if w else visual/(name+'.stl')))
    source=reader
    if name=='Intake':
        dec=vtkQuadricDecimation()
        dec.SetInputConnection(reader.GetOutputPort())
        dec.SetTargetReduction(.95)
        source=dec
    normals=vtkPolyDataNormals()
    normals.SetInputConnection(source.GetOutputPort())
    normals.SetFeatureAngle(38)
    normals.Update()
    poly=normals.GetOutput()
    pts=vtk_to_numpy(poly.GetPoints().GetData()).copy()
    # W print exports are bed-oriented. Return them to CAD coordinates.
    if w: pts[:,2]+= -11 if name=='InternalMount' else -42
    return pts,vtk_to_numpy(poly.GetPointData().GetNormals()).copy(),vtk_to_numpy(poly.GetPolys().GetConnectivityArray()).copy()

def y_up(points):
    return np.column_stack((points[:,0],points[:,2],-points[:,1]))

def track(node,path,keys,interp):
    idx=len(clip['samplers'])
    clip['samplers'].append(dict(input=accessor([k[0] for k in keys],'SCALAR'),
        output=accessor([k[1] for k in keys],'VEC3'), interpolation=interp))
    clip['channels'].append(dict(sampler=idx,target=dict(node=node,path=path)))

# Each exterior component joins the curb on the bench, then travels with it.
steps=[
 ('Curb','c79358',0,0,0,True), ('ScreenEnvelope','a5afb3',1,3,24,True),
 ('UpperRing','d58384',3.4,5.5,27,True), ('Lid','477c85',6,8.5,37,True),
 ('LidScrews','808993',9,11,-25,True), ('FairingTip','619aa0',11.5,14,-29,True),
 ('CentreScrew','9099a2',14.3,16,-28,True), ('Roof','a3abad',16.5,16.5,0,False),
 ('InternalMount','788f7c',20.5,23,-32,False), ('RoofScrews','85909a',23.5,26,-30,False),
 ('Intake','4c5359',26.5,29,-34,False), ('ScreenGuard','65867f',29.5,32,-28,False),
 ('FanScrews','9aa6af',32.5,35,-30,False)]
for idx,(name,color,start,end,offset,exterior) in enumerate(steps):
    pts,norm,tri=geometry(name)
    rgb=[(int(color[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    doc['materials'].append(dict(name=name,doubleSided=name=='ScreenEnvelope',pbrMetallicRoughness=dict(
        baseColorFactor=rgb+[1],metallicFactor=.45 if 'Screw' in name or name=='Roof' else .05,roughnessFactor=.52)))
    primitive=dict(attributes=dict(POSITION=accessor(y_up(pts)*.001,'VEC3'),
        NORMAL=accessor(y_up(norm),'VEC3')),indices=accessor(np.asarray(tri).ravel(),'SCALAR',5125),material=idx)
    doc['meshes'].append(dict(name=name,primitives=[primitive]))
    doc['nodes'].append(dict(name=name,mesh=idx))
    doc['scenes'][0]['nodes'].append(idx)
    if start: track(idx,'scale',[(0,[0]*3),(start,[1]*3)],'STEP')
    base=40 if exterior else 0
    heights={0:base+offset,start:base+offset,end:base}
    if exterior: heights.update({17.5:base,20:0})
    track(idx,'translation',[(t,[0,h*.001,0]) for t,h in sorted(heights.items())],'LINEAR')
data.extend(bytes(-len(data)%4))
doc['buffers']=[dict(byteLength=len(data))]
header=json.dumps(doc,separators=(',',':')).encode()
header+=b' '*(-len(header)%4)
out=here/'Vent-W-assembly.glb'
out.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(header)+len(data))+struct.pack('<I4s',len(header),b'JSON')+header+struct.pack('<I4s',len(data),b'BIN\0')+data)
print(out, out.stat().st_size)
