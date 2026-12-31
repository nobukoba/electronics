"""Draw the absolute SHIELD-referenced cold mismatch comparison."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
out=Path(__file__).resolve().parents[1]/'timing/short5/stability/fab'
t,g,f=np.loadtxt(out/'cold.csv',delimiter=',',skiprows=1).T
ink='#132f48'
sub='#496177'
red='#bd4734'
green='#007766'
size=2
im=Image.new('RGB',(2200,1170),'#f6f9fb')
draw=ImageDraw.Draw(im)
def label(x,y,s,h=16,c=ink,bold=False,anchor='lm'):
    font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',h*size)
    draw.text((size*x,size*y),s,font=font,fill=c,anchor=anchor)
def line(a,b,c,w=1):
    draw.line([tuple(size*v for v in p) for p in (a,b)],fill=c,width=w*size)
label(44,45,'PP417    /    Cold cable reflection',30,bold=True)
label(44,86,'0 °C    |    1 m, 48 Ω line    |    52 Ω termination + 5 pF    |    nominal PCB    |    ngspice',18,sub)
for x,c,s in [(710,red,'Y1G    10 kΩ'),(898,green,'Y1F    5.6 kΩ')]:
    line((x,45),(x+28,45),c,4)
    label(x+38,45,s,16,c,True)
def graph(left,right,a,b,lo,hi,xt,yt,title):
    top,bot=177,472
    label(left,137,title,19,bold=True)
    X=lambda v:left+(right-left)*(v-a)/(b-a)
    Y=lambda v:bot-(bot-top)*(v-lo)/(hi-lo)
    draw.rectangle((2*left,2*top,2*right,2*bot),fill='white')
    for u in xt:
        line((X(u),top),(X(u),bot),'#dce5eb')
        label(X(u),bot+21,str(u),14,sub,anchor='mm')
    for u in yt:
        line((left,Y(u)),(right,Y(u)),'#dce5eb')
        label(left-12,Y(u),str(u),14,sub,anchor='rm')
    label((left+right)/2,bot+48,'Time (ns)',15,sub,anchor='mm')
    if lo>-30:
        for x in range(left,right-6,11):
            line((x,Y(-10)),(x+6,Y(-10)),ink,2)
    for trace,c in [(g,red),(f,green)]:
        points=[(2*X(u),2*Y(v)) for u,v in zip(t,trace) if a<=u<=b and lo<=v<=hi]
        draw.line(points,fill=c,width=5)
        if lo>-30:
            j=np.argmin(np.where((t>=38)&(t<=41),trace,np.inf))
            x,y=X(t[j]),Y(trace[j])
            draw.ellipse((2*x-7,2*y-7,2*x+7,2*y+7),fill=c)
            label(x+15,y+12,f'{trace[j]:.2f} mV',16,c,True)
graph(85,505,20,45,-850,60,range(20,46,5),range(-800,1,200),'Receiver voltage (mV)')
graph(597,1050,36,43,-16,18,range(36,44),range(-15,16,5),'Reflected pulse (mV)')
label(44,557,'R7 comparison   /   SHIELD reference, including DC offset. Dashed line at −10 mV.',16,sub)
im.resize((1100,585),Image.Resampling.LANCZOS).save(out/'cold.png')
