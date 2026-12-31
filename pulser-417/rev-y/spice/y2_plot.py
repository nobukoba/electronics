from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
out=Path(__file__).resolve().parents[1]/'timing/Y2'
im=Image.new('RGB',(2160,1260),'#f5f8fa')
d=ImageDraw.Draw(im)
ink='#15304a'
def label(x,y,s,h=15,c=ink,b=False,a='lm'):
    d.text((2*x,2*y),s,font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',2*h),fill=c,anchor=a)
label(44,40,'PP417    /    Rev Y2     +     Cable reflections',26,b=True)
label(44,76,'ngspice   |   25 C    |    50 ohm line and termination    |    5 pF    |    relative to pre-pulse baseline')
curves=[]
for j,(i,c,name) in enumerate([(45,'#cc512b','3 m   /   Y2'),(9,'#205ab4','1 m   /   Y2'),(148,'#00806b','3 m   /   Y2 + RX network, R9 = 0.68 ohm')]):
    x=[45,255,475][j]
    d.line((2*x,230,2*x+66,230),c,6)
    label(x+42,115,name,16,c,True)
    t,v=np.loadtxt(out/f'wave{i}.csv',delimiter=',',skiprows=1).T
    curves.append((t,v+(.7389206 if i==148 else .740269),c))
def panel(x,w,xt,yt,title):
    top,bot=190,530
    X=lambda a:2*(x+w*(a-xt[0])/(xt[-1]-xt[0]))
    Y=lambda a:2*(bot-(bot-top)*(a-yt[0])/(yt[-1]-yt[0]))
    label(x,161,title,18,b=True)
    d.rectangle((2*x,2*top,2*(x+w),2*bot),'white')
    if xt[0]==25:d.rectangle((X(25),Y(2),X(120),Y(-2)),'#d6f3e8')
    for u in xt:
        d.line((X(u),top*2,X(u),bot*2),'#d9e1ea',2)
        label(X(u)/2,550,str(u),14,a='mm')
    for u in yt:
        d.line((2*x,Y(u),2*(x+w),Y(u)),'#aebccd' if u==0 else '#d9e1ea',2)
        label(x-9,Y(u)/2,str(u),14,a='rm')
    for t,v,c in curves:
        k=(t>=xt[0])&(t<=xt[-1])
        d.line(list(zip(X(t[k]),Y(v[k]))),c,4)
    label(x+w/2,582,'Time from peak (ns)',16,a='mm')
panel(80,375,[-5,0,5,10,15,20],[-900,-750,-600,-450,-300,-150,0,50],'Main pulse   /   mV')
panel(540,495,[25,40,60,80,100,120],[-8,-4,-2,0,2,4,8,12,16],'Tail   /   mV     (green band = +/-2 mV)')
im.resize((1080,630),Image.Resampling.LANCZOS).save(out/'wave.png')
