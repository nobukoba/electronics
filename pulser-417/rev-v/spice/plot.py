from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
import sys
name=sys.argv[1] if len(sys.argv)>1 else 'direct'
x,g,a,b=np.loadtxt(root/(name+'.csv'),delimiter=',',skiprows=1).T
import sys
zoom='--edge' in sys.argv
if zoom:
    take=(x>=-1.2)&(x<=1.2)
    x,g,a,b=[v[take] for v in (x,g,a,b)]
im=Image.new('RGB',(2160,1160),'white')
d=ImageDraw.Draw(im)
def label(x,y,t,size=19,color='#1a3146',anchor='lm'):
    d.text((x*2,y*2),t,color,ImageFont.truetype('arial.ttf',size*2),anchor=anchor)
def line(p,c,w=1):
    d.line([(i*2,j*2) for i,j in p],c,width=w*2,joint='curve')
X=lambda t:95+(t+1.2)*390 if zoom else 95+(t+3)*52
Y=lambda v:145-0.40*v
label(48,37,'PM4  /  Plastic scintillator + PMT',28)
label(1030,37,{'direct':'Direct','shared':'Shared PCB + 1 m','field':'SMA only + 1 m'}[name]+'   /   2.5 V   50 ohm',18,anchor='rm')
for h in range(-800,1,160):
    line([(95,Y(h)),(1031,Y(h))],'#d8e3ea')
    label(80,Y(h),str(h),17,anchor='rm')
for i in ([-1.2,-.9,-.6,-.3,0,.3,.6,.9,1.2] if zoom else [-3,0,2,4,6,8,10,12,15]):
    line([(X(i),112),(X(i),500)],'#d8e3ea')
    label(X(i),518,str(i),17,anchor='mm')
label(48,113,'mV',16)
label(555,552,'Time from leading 50% crossing (ns)',18,anchor='mm')
for y,c,i,legend in [(a,'#c78234',380,'Rev U   /   RLC'),(b,'#008878',610,'Rev V   /   2 coils'),(g,'#192d50',82,'PM4 scaled to -800 mV')]:
    line([(i,82),(i+44,82)],c,4)
    label(i+55,82,legend,18)
    if y is g:
        for t,v in zip(x[::10],y[::10]):
            u,w=X(t)*2,Y(v)*2
            d.ellipse((u-4,w-4,u+4,w+4),fill=c)
    else: line(list(zip(X(x),Y(y))),c,3)
im.resize((1080,580),Image.Resampling.LANCZOS).save(root/(name+'.png'))
