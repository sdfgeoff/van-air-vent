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
files={}
for path in root.glob('*.stl'):
 data=path.read_bytes();arr=np.frombuffer(data,offset=84,dtype=np.dtype([('normal','<f4',(3,)),('tri','<f4',(3,3)),('att','<u2')]))
 files[path.stem]=arr['tri']
@functools.lru_cache(None)
def sprite(name,view):
    raw=files[name]; theta=1.30 if view=='section' else .73
    right=np.array([math.cos(theta),math.sin(theta),0]); horiz=np.array([-math.sin(theta),math.cos(theta),0]);up=np.array([0,0,1])
    el={'top':.47,'bottom':-.54,'section':.17}[view]
    vert=up*math.cos(el)+horiz*math.sin(el); front=up*math.sin(el)-horiz*math.cos(el)
    a=raw @ right*1.6;b=-(raw @ vert)*1.6; d=(raw@front).mean(axis=1)
    xmin,ymin=math.floor(a.min())-2,math.floor(b.min())-2
    im=Image.new('RGBA',(math.ceil(a.max())-xmin+3,math.ceil(b.max())-ymin+3))
    draw=ImageDraw.Draw(im)
    normal=np.cross(raw[:,1]-raw[:,0],raw[:,2]-raw[:,0]); normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-9)
    light=.76+.22*np.maximum(normal@np.array([-.4,-.48,.78]),0)+.09*np.maximum(normal@front,0)
    h=colors[name.removeprefix('Section')][1:];base=np.array([int(h[i:i+2],16) for i in (0,2,4)])
    shades=np.minimum(255,light[:,None]*base).astype(int)
    pts=np.stack([a-xmin,b-ymin],axis=2).round().astype(int)
    for j in np.argsort(d):
        if normal[j]@front<-.005:continue
        draw.polygon([tuple(i) for i in pts[j]],fill=tuple(shades[j]))
    if name=='MeshDisc':
        arr=np.array(im);Y,X=np.indices(arr.shape[:2]);arr[:,:,3]=np.where(((X+Y)%5==0)|((X-Y)%5==0),arr[:,:,3],0);im=Image.fromarray(arr)
    return im,xmin,ymin,math.cos(el)
stages=[
 ('Bed the flange','ROOF SIDE','Dry-fit the tray on a flat roof coupon. Apply continuous compatible bedding around the air opening and all eight fasteners. Point the shield forward.','top',['BackingRing','Roof','RainTray','ThroughBolts'],{'RainTray':63,'BackingRing':-42,'ThroughBolts':95}),
 ('Secure the hood','ROOF SIDE','Through-bolt the flange to the backing ring using sealing washers and locknuts. Attach the hood to its four posts. The drainage perimeter stays open.','top',['Roof','RainTray','ThroughBolts','FixedHood'],{'FixedHood':82}),
 ('Fit the fan','CABIN SIDE','Assemble the fan, screen and guard on their carrier. Connect its lead. Two accessible M4 thumb screws secure the complete cassette to the backing ring.','bottom',['FixedHood','RainTray','Roof','BackingRing','FanCarrier','Fan','MeshDisc','ScreenGuard'],{'FanCarrier':-65,'Fan':-65,'MeshDisc':-65,'ScreenGuard':-65}),
 ('Close for travel','CABIN SIDE','Power off, disconnect and remove the cassette. Insert the domed travel blank from inside and secure it with the same two thumb screws. Store the cassette.','bottom',['FixedHood','RainTray','Roof','BackingRing','TravelBlank'],{'TravelBlank':-83}),
 ('Seal at the roof','FORE–AFT SECTION','The blank compresses its gasket against the underside of the curb lip. Its crown sheds water onto the exterior tray. The roof bedding and fixed hood stay in place.','section',['SectionRainTray','SectionBackingRing','SectionTravelBlank','SectionSeal','SectionFixedHood'],{})]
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
    d.text((46,32),'VAN BUILD    /    140 MM EXHAUST',font=font(20,True),fill='#28645c')
    d.text((1025,32),'REVISION   D',font=font(20,True),fill='#28645c')
    d.line((46,86,1232,86),fill='#b8c3be',width=2)
    d.text((46,141),f'0{i+1}  /  '+tag,font=font(17,True),fill='#976247')
    d.text((46,195),title,font=font(33,True),fill='#253a38')
    wrap(d,body,46,268);d.line((440,115,440,589),fill='#c9cec8')
    p=min(1,max(0,(t-.15)/.58));p=p*p*(3-2*p)
    for name in names:
        pic,x,y,c=sprite(name,view);pos=trav.get(name,0)*(1-p)
        im.paste(pic,(int(848+x),int(338+y-1.6*c*pos)),pic)
    d=ImageDraw.Draw(im)
    d.text((46,643),'FLAT ROOF    /    PETG BENCH PROTOTYPE',font=font(15,True),fill='#536761')
    d.text((1008,643),'SHEET   '+str(i+1)+'  OF  5',font=font(15),fill='#536761')
    return im
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15','-i','-','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Assembly-D.mp4'],stdin=subprocess.PIPE)
for i in range(len(stages)):
    for j in range(105):
        im=render(i,j/104);proc.stdin.write(im.tobytes())
        if j==25:im.resize((640,360)).save(root/f'stage{i}.jpg')
proc.stdin.close();assert proc.wait()==0
