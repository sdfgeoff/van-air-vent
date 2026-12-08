"""Illustrate the actual CAD meshes with an orthographic camera and staged assembly."""
from pathlib import Path
import math, subprocess, struct, functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1280,720
root=Path('visual')
colors=dict(RainTray='#d6a55d',CabinReducer='#49757b',DripCap='#eee8da',StormCup='#627482',ScreenGuard='#d68e54',Roof='#9faeb0',Bedding='#564735',Fan='#404954',MeshDisc='#727e7b',CupSeal='#363d42',RoofBolts='#81868b',RoofNuts='#81868b',FanBolts='#81868b',CapBolts='#81868b',CupBolts='#81868b')
def font(size,bold=False):return ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
files={}
for path in root.glob('*.stl'):
 data=path.read_bytes();arr=np.frombuffer(data,offset=84,dtype=np.dtype([('normal','<f4',(3,)),('tri','<f4',(3,3)),('att','<u2')]))
 files[path.stem]=arr['tri']
@functools.lru_cache(None)
def sprite(name,view):
    raw=files[name]; theta=.58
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
steps=[
('01','Roof stack','top','Bed the rain tray','Continuous butyl under the flange surrounds the opening and all eight roof bolts. Align the tray with the rigid, flat roof land.',['Roof','Bedding','RainTray'],{'RainTray':85,'Bedding':32}),
('02','Cabin side','bottom','Clamp the roof','Raise the reducer. Fit eight M5 through-bolts with sealing washers above and washers and locknuts below. Tighten evenly.',['RainTray','Bedding','Roof','CabinReducer','RoofBolts','RoofNuts'],{'CabinReducer':-87,'RoofBolts':44,'RoofNuts':-112}),
('03','Roof side','top','Fit the weather cap','Install four M3 inserts in the tray posts first. Seat the cap and fit four flush countersunk screws. Keep the outer drainage gap open.',['CabinReducer','Roof','Bedding','RainTray','RoofBolts','DripCap','CapBolts'],{'DripCap':92,'CapBolts':129}),
('04','Cabin side','bottom','Mount the fan','Install the M4 inserts before assembly. Point the airflow arrow toward the roof. Pass the cable through the 15 mm port and seal its grommet.',['DripCap','Roof','CabinReducer','Fan'],{'Fan':-76}),
('05','Cabin side','bottom','Trap the flyscreen','Seat the mesh disc in the guard recess. Four M4 screws pass through guard and fan into the reducer. Open vents elsewhere for make-up air.',['Roof','CabinReducer','Fan','MeshDisc','ScreenGuard','FanBolts'],{'MeshDisc':-39,'ScreenGuard':-67,'FanBolts':-100}),
('06','Cabin side','bottom','Close for travel','Switch the fan off. Compress the rim gasket with four M4 screws. Remove this blind cup completely before running the fan.',['Roof','CabinReducer','Fan','MeshDisc','ScreenGuard','FanBolts','CupSeal','StormCup','CupBolts'],{'CupSeal':-30,'StormCup':-65,'CupBolts':-97}),
('07','Open vent section','section','Follow the rain path','Air crosses the inner curb, turns under the hanging baffle and exits at the skirt. Water caught in the tray drains outward. Bench-test before cutting the roof.',['SectionCabinReducer','SectionRainTray','SectionDripCap'],{})]
# Painter-order layers are explicitly listed from far to near for each camera.
def wrap(draw,text,x,y,maxwidth,f,fill):
    words=text.split();buf=''
    for w in words:
        line=(buf+' '+w).strip()
        if draw.textlength(line,font=f)>maxwidth and buf:
            draw.text((x,y),buf,font=f,fill=fill);y+=35;buf=w
        else:buf=line
    draw.text((x,y),buf,font=f,fill=fill)
def render(step,t):
 n,tag,view,title,body,names,travel=step
 im=Image.new('RGB',(W,H),'#f3f0e8');d=ImageDraw.Draw(im)
 d.text((48,35),'VAN BUILD   /   ROOF VENT 140',font=font(19,True),fill='#256058')
 d.line((48,89,1232,89),fill='#b3bdb4',width=2)
 d.text((48,148),n+'   /   '+tag.upper(),font=font(17,True),fill='#9a583c')
 d.text((48,201),title,font=font(32,True),fill='#223837')
 wrap(d,body,48,280,370,font(22),'#344c49')
 d.line((450,122,450,595),fill='#c9cfc6')
 p=min(1,max(0,(t-.14)/.56));p=p*p*(3-2*p)
 for name in names:
    pic,x,y,c=sprite(name,view)
    im.paste(pic,(int(844+x),int(330+y-1.6*c*travel.get(name,0)*(1-p))),pic)
 d=ImageDraw.Draw(im)
 d.text((48,641),'PETG   /   SNAPMAKER A350',font=font(16,True),fill='#536761')
 d.text((875,641),'FLAT-ROOF PROTOTYPE     '+n+' / 07',font=font(16),fill='#536761')
 return im
if __name__=='__main__':
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15','-i','-','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Assembly.mp4'],stdin=subprocess.PIPE)
 for i,step in enumerate(steps):
    for j in range(78):
      img=render(step,j/77)
      proc.stdin.write(img.tobytes())
      if j==19:img.resize((480,270)).save(root/f'step-{i}.jpg')
 proc.stdin.close();assert proc.wait()==0
