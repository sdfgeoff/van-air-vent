"""Render the removable curb from above and mark the verified clearance band."""
from movie import cad_view,renderer,window,actors,actor_for,colors,font
from PIL import Image, ImageDraw
from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
from vtkmodules.util.numpy_support import vtk_to_numpy
import numpy as np
colors['Passage']='#38a6a4'
cad_view('top',['Curb'],{})
def plan(mark):
    if mark: renderer.AddActor(actor_for('Passage'))
    camera=renderer.GetActiveCamera()
    camera.SetPosition(0,0,650);camera.SetFocalPoint(0,0,0);camera.SetViewUp(0,1,0)
    camera.SetParallelScale(77);window.Render()
    snap=vtkWindowToImageFilter();snap.SetInput(window);snap.ReadFrontBufferOff();snap.Update()
    pixels=vtk_to_numpy(snap.GetOutput().GetPointData().GetScalars())
    w,h=window.GetSize()
    image=Image.fromarray(pixels.reshape(h,w,3)[::-1]);a=(w-h)//2
    return image.crop((a,0,a+h,h)).resize((420,420),Image.Resampling.LANCZOS)
out=Image.new('RGB',(900,515),'#f3f0e8');d=ImageDraw.Draw(out)
for i,t in enumerate(['Curb with lid removed','Verified drainage clearance']):
    out.paste(plan(i),(15+i*450,46))
    d.text((22+i*450,12),t,font=font(22,True),fill='#28453f')
d.text((20,475),'Teal shows open space for water between the lip and all eight support feet.',font=font(18),fill='#28453f')
out.save('Drainage-K.png')
