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
# Sample the actual lid rotation about its stainless pivot for the operating sequence.
for name in ('WeatherLid','SectionWeatherLid','Handle'):
    for i in range(25):
        a=math.radians(1.4*i/24);R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
        k=name+str(i);files[k]=(files[name]-[0,-131,12])@R.T+[0,-131,12]
        colors[k.removeprefix('Section')]=colors['WeatherLid']
stages=[
 ('One roof opening','TOPSIDE','Cut one 134 mm circle on a flat test panel. Bed the tray; six internal M4 screws clamp the backing ring through that same opening. The shield faces forward.','top',['BackingClamp','Roof','RainTray'],{'RainTray':80,'BackingClamp':-45}),
 ('Fit the offset carrier','CABIN SIDE','Screw the carrier to the clamp ring, with the fan 20 mm forward. Fit the keeper at the rear, then the upward-facing fan, insect mesh and guard.','bottom',['RainTray','Roof','BackingClamp','OffsetFanCarrier','CabinKeeper','Fan','MeshDisc','ScreenGuard'],{'OffsetFanCarrier':-22,'CabinKeeper':-44,'Fan':-50,'MeshDisc':-78,'ScreenGuard':-94}),
 ('Pin the hinge','TOPSIDE','Place the continuous gasket on the dry curb. Feed the handle through its slot, align the three knuckles and insert the retained 4 mm hinge pin.','top',['Roof','RainTray','Gasket','WeatherLid','HingePin'],{'WeatherLid':82,'Gasket':32}),
 ('Vent while parked','CABIN SIDE','Support the tab and withdraw the tethered 3 mm pin. Push the tab upward, then reinsert the pin through the lower tab hole and both keeper cheeks.','bottom',['WeatherLid','RainTray','BackingClamp','OffsetFanCarrier','Fan','ScreenGuard','Handle','CabinKeeper','LockPin'],{}),
 ('Seal for travel','FORE–AFT SECTION','Switch off the fan. Remove the pin, draw the tab down and pin the upper hole. The lid presses onto the curb gasket; the outer tray drains to the roof.','section',['SectionBackingClamp','SectionOffsetFanCarrier','SectionFan','SectionRainTray','SectionScreenGuard','SectionWeatherLid','SectionCabinKeeper'],{})]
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
    d.text((1025,32),'REVISION   C',font=font(20,True),fill='#28645c')
    d.line((46,86,1232,86),fill='#b8c3be',width=2)
    d.text((46,141),f'0{i+1}  /  '+tag,font=font(17,True),fill='#976247')
    d.text((46,195),title,font=font(33,True),fill='#253a38')
    wrap(d,body,46,268);d.line((440,115,440,589),fill='#c9cec8')
    p=min(1,max(0,(t-.15)/.58));p=p*p*(3-2*p)
    q=min(1,max(0,(t-.34)/.32));q=q*q*(3-2*q)
    for name in names:
        pos=trav.get(name,0)*(1-p);key=name
        if i==3 and name in ('WeatherLid','Handle'):key=name+str(round(24*q))
        if i==4 and name=='SectionWeatherLid':key=name+str(round(24*(1-q)))
        pic,x,y,c=sprite(key,view);dx=0
        if name=='LockPin':
            dx=-55*max(0,min(1,(t-.10)/.20,(.9-t)/.2))
        if name=='HingePin':dx=-75*(1-p)
        im.paste(pic,(int(848+x+dx),int(338+y-1.6*c*pos)),pic)
    d=ImageDraw.Draw(im)
    if i>=3:d.text((535,515),('OPEN   •   24.32 mm maximum height' if i==3 else 'CLOSED   •   17.50 mm maximum height'),font=font(19,True),fill='#32665c')
    d.text((46,643),'FLAT ROOF    /    PETG BENCH PROTOTYPE',font=font(15,True),fill='#536761')
    d.text((1008,643),'SHEET   '+str(i+1)+'  OF  5',font=font(15),fill='#536761')
    return im
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15','-i','-','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Assembly-C.mp4'],stdin=subprocess.PIPE)
for i in range(len(stages)):
    for j in range(105):
        im=render(i,j/104);proc.stdin.write(im.tobytes())
        if j==25:im.resize((640,360)).save(root/f'stage{i}.jpg')
proc.stdin.close();assert proc.wait()==0
