"""Illustrate the actual CAD meshes with an orthographic camera and staged assembly."""
from pathlib import Path
import math, subprocess, struct, functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1280,720
root=Path('visual')
colors=dict(RainTray='#d6a55d',CabinReducer='#49757b',DripCap='#eee8da',StormCup='#627482',ScreenGuard='#d68e54',Roof='#9faeb0',Bedding='#564735',Fan='#404954',MeshDisc='#727e7b',CupSeal='#363d42',RoofBolts='#81868b',RoofNuts='#81868b',FanBolts='#81868b',CapBolts='#81868b',CupBolts='#81868b')
def font(size,bold=False):return ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
colors.update(OffsetFanCarrier='#739090',RainTray='#cd9762', BackingClamp='#607777', CabinKeeper='#ad7154', WeatherLid='#64888a', LockPin='#b55a34', HingePin='#8d959b', Gasket='#466459',Handle='#64888a')
colors.update(BackingRing='#587476', FixedHood='#598386', FanCarrier='#839c8d', TravelBlank='#bd7758', Seal='#455f4f', ThroughBolts='#839092')
colors.update(DrainingPan='#cb9a66', RearHood='#689393', FanIntake='#56625e', FanExhaust='#56625e', IntakeMesh='#737f79')
# Render every visible solid into the same OpenGL depth buffer.
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkWindowToImageFilter
from vtkmodules.vtkRenderingOpenGL2 import vtkEGLRenderWindow
from vtkmodules.util.numpy_support import vtk_to_numpy

scene_w,scene_h=802,502
supersample=2
renderer=vtkRenderer()
renderer.SetBackground(243/255,240/255,232/255)
window=vtkEGLRenderWindow()
window.SetOffScreenRendering(True)
window.SetMultiSamples(0)
window.SetSize(scene_w*supersample,scene_h*supersample)
window.AddRenderer(renderer)
actors={}

def screen_wires(bounds):
    # Open spaces between threads do not write depth. The CAD disc gives the rim and elevation.
    coordinates=vtkPoints()
    quads=vtkCellArray()
    radius=(bounds[1]-bounds[0])/2
    for axis in (0,1):
        z=(bounds[4]+bounds[5])/2+.05*axis
        for index in range(-35,36):
            mid=2.*index
            lo,hi=mid-.19,mid+.19
            lengths=[math.sqrt(radius*radius-v*v) for v in (lo,hi)]
            extent=min(lengths)
            spans=[(-extent,extent)]
            for along,across in [(0,0),(42.5,0),(-42.5,0),(0,42.5),(0,-42.5)]:
                offset=abs(mid-across)
                if offset<2.25:
                    reach=math.sqrt(2.25**2-offset**2)
                    spans=[(u,v) for a,b in spans for u,v in [(a,min(b,along-reach)),(max(a,along+reach),b)] if u<v]
            for start,end in spans:
                quads.InsertNextCell(4)
                for x,y in [(lo,start),(hi,start),(hi,end),(lo,end)]:
                    if axis:x,y=-y,x
                    quads.InsertCellPoint(coordinates.InsertNextPoint(x,y,z))
    mesh=vtkPolyData()
    mesh.SetPoints(coordinates)
    mesh.SetPolys(quads)
    return mesh

def actor_for(name):
    if name not in actors:
        stl=vtkSTLReader()
        stl.SetFileName(str(root/(name+'.stl')))
        stl.Update()
        shape=stl.GetOutput()
        if name=='ScreenEnvelope':
            shape=screen_wires(shape.GetBounds())
        normals=vtkPolyDataNormals()
        normals.SetInputData(shape)
        normals.SetFeatureAngle(38)
        mapper=vtkPolyDataMapper()
        mapper.SetInputConnection(normals.GetOutputPort())
        actor=vtkActor()
        actor.SetMapper(mapper)
        prop=actor.GetProperty()
        prop.SetColor(*(n/255 for n in bytes.fromhex(colors[name][1:])))
        prop.SetAmbient(.23)
        prop.SetDiffuse(.77)
        actors[name]=actor
    return actors[name]

def cad_view(view,names,heights,underside=False):
    renderer.RemoveAllViewProps()
    for name in names:
        actor=actor_for(name)
        actor.SetPosition(0,0,heights.get(name,0))
        renderer.AddActor(actor)
    theta=.73
    el=1.02 if underside else (.51 if view=='top' else -.59)
    if underside:el=-el
    direction=np.array([math.sin(theta)*math.cos(el),-math.cos(theta)*math.cos(el),math.sin(el)])
    focus=np.array([0.,16.,-7.])
    cam=renderer.GetActiveCamera()
    cam.SetFocalPoint(*focus)
    cam.SetPosition(*(focus+direction*650))
    cam.SetViewUp(0,0,1)
    cam.ParallelProjectionOn()
    cam.SetParallelScale(114)
    cam.SetClippingRange(300,1000)
    window.Render()
    grab=vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.ReadFrontBufferOff()
    grab.ShouldRerenderOff()
    grab.Update()
    pixels=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars())
    im=Image.fromarray(pixels.reshape(scene_h*supersample,scene_w*supersample,3)[::-1])
    return im.resize((scene_w,scene_h),Image.Resampling.LANCZOS)
colors.update(Lid='#527d81',Curb='#ca945d',InternalMount='#73908b',Intake='#666966')
colors['FairingTip']='#5a8e90'
colors['ScreenEnvelope']='#aaa58c'
colors.update({x:'#525e65' for x in ['RoofScrews','LidScrews','FanScrews','CentreScrew']})
colors['ScreenGuard']='#698584'
colors.update(LowerRing='#995c78',UpperRing='#ba7992')
stages=[
 ('Bond the rim','BENCH ASSEMBLY','Punch the five holes. Sandwich the mesh perimeter between the two rings and bond them flat. Let the adhesive cure.','top',['LowerRing','ScreenEnvelope','UpperRing'],{'LowerRing':-20,'UpperRing':20}),
 ('Fit the spike','UNDERSIDE OF LID','Turn the lid crown down. Align the carrier and clamp the mesh between lid and tip with the centre M4 screw.','bottom',['Lid','FairingTip','ScreenEnvelope','UpperRing','LowerRing','CentreScrew'],{'UpperRing':-20,'LowerRing':-20,'ScreenEnvelope':-20,'FairingTip':-38,'CentreScrew':-53}),
 ('Seat the carrier','FOUR LID SCREWS','Lower the lid assembly into the curb recess. Start all four lid screws from below through the mesh. Roof screws stay fitted.','bottom',['Curb','InternalMount','Lid','FairingTip','ScreenEnvelope','UpperRing','LowerRing','LidScrews'],{'Lid':35,'FairingTip':35,'ScreenEnvelope':35,'UpperRing':35,'LowerRing':35,'LidScrews':-45}),
 ('Install the fan','INTAKE','Fit the padded fan with its airflow arrow into the van. Fit the bare cabin guard with four M4 x 35 screws.','bottom',['InternalMount','Roof','Curb','Lid','Intake','ScreenGuard','FanScrews'],{'Intake':-18,'ScreenGuard':-36,'FanScrews':-52})]
def wrap(d,text,x,y):
    f=font(22);line=''
    for w in text.split():
        test=(line+' '+w).strip()
        if d.textlength(test,font=f)>360 and line:d.text((x,y),line,font=f,fill='#384a48');y+=32;line=w
        else:line=test
    d.text((x,y),line,font=f,fill='#384a48')
def render(i,t):
    title,tag,body,view,names,trav=stages[i]
    im=Image.new('RGB',(W,H),'#f3f0e8');d=ImageDraw.Draw(im)
    d.text((46,32),'VAN BUILD    /    120 MM ROOF VENT',font=font(20,True),fill='#28645c')
    d.text((1025,32),'REVISION   U',font=font(20,True),fill='#28645c')
    d.line((46,86,1232,86),fill='#b8c3be',width=2)
    d.text((46,141),f'0{i+1}  /  '+tag,font=font(17,True),fill='#976247')
    d.text((46,195),title,font=font(33,True),fill='#253a38')
    wrap(d,body,46,268);d.line((440,115,440,589),fill='#c9cec8')
    p=min(1,max(0,(t-.15)/.58));p=p*p*(3-2*p)
    heights={name:dz*(1-p) for name,dz in trav.items()}
    im.paste(cad_view(view,names,heights,i==4),(459,92))
    d=ImageDraw.Draw(im)
    d.text((46,643),'FLAT ROOF    /    PETG BENCH PROTOTYPE',font=font(15,True),fill='#536761')
    d.text((1008,643),'SHEET   '+str(i+1)+'  OF  4',font=font(15),fill='#536761')
    return im
def encode():
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15','-i','-','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Assembly-U.mp4'],stdin=subprocess.PIPE)
    for i in range(len(stages)):
        cache={}
        for j in range(105):
            key=0 if i==4 or j<16 else min(j,76)
            if key not in cache:cache[key]=render(i,key/104)
            im=cache[key];proc.stdin.write(im.tobytes())
            if j==25:im.resize((640,360)).save(root/f'stage{i}.jpg')
    proc.stdin.close();assert proc.wait()==0

if __name__=='__main__':
    encode()
