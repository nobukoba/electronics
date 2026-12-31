from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
h=.16
s=np.load(root/f'plane{h}.npz')
x,y,p=s['x'],s['y'],s['p']
pal=np.array([[13,25,49],[30,56,110],[34,134,153],[102,201,171],[251,215,121],[255,104,51],[255,249,224]])
def color(z):
    return np.stack([np.interp(z,np.linspace(-60,0,len(pal)),v) for v in pal.T],axis=-1).astype('u1')
im=Image.new('RGB',(1420,720),'#f7f9fb')
d=ImageDraw.Draw(im)
def label(x,y,msg,sz=20,c='#143147',b=False,a='lm'):
    d.text((x,y),msg,anchor=a,font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',sz),fill=c)
label(40,45,'PP417   /   REV Y      +      SMA   /   3D FDTD',32,b=True)
label(1380,45,'REVERSE TEST    /    0.16 mm grid    /    220 ps',20,a='rm')
label(40,102,'Peak field near bottom copper   /   case fitted',24,b=True)
label(822,102,'Open C7 pad   /   1 V Gaussian excitation',24,b=True)
A=Image.fromarray(color(20*np.log10(np.maximum(p[::-1],1e-9)/p.max())))
im.paste(A.resize((740,552),Image.Resampling.BILINEAR),(40,138))
def xy(u,v):return 40+740*(u-x[0])/(x[-1]-x[0]),138+552*(y[-1]-v)/(y[-1]-y[0])
d.rectangle([xy(0,25.5),xy(31.15,0)],outline='#c9e4ec',width=2)
for u,v,name in [(6.6,13.1,'C7'),(-5,13.1,'SMA')]:
    i,j=xy(u,v)
    d.ellipse((i-6,j-6,i+6,j+6),outline='white',width=2)
    d.line([(i,j-6),(i,j-40)],fill='white',width=2)
    label(i,j-55,name,18,'white',True,'mm')
im.paste(Image.fromarray(color(np.linspace(-60,0,250)[None,:])).resize((250,14)),(66,646))
label(66,674,'-60 dB',15,'white')
label(316,674,'0 dB',15,'white',a='rm')
t,w,a,_,_,b,_,_=np.loadtxt(root/f'whole{h}.csv',delimiter=',',skiprows=1).T
X=lambda v:871+(v-70)*483/150
for lo,hi,top,bottom,ticks,title,series in [(0,1.2,178,367,[0,.4,.8,1.2],'V',[(a,'#ec8747'),(b,'#147d85')]),(-12,12,465,630,[-12,-6,0,6,12],'mV',[((b-a)*1000,'#504a96')])]:
    Y=lambda v:bottom-(bottom-top)*(v-lo)/(hi-lo)
    for v in ticks:
        d.line((871,Y(v),1354,Y(v)),fill='#cfdbe5',width=2)
        label(860,Y(v),str(v),16,a='rm')
    for v in [70,100,130,160,190,220]:
        label(X(v),bottom+20,str(v),16,a='mm')
    for v,c in series:
        d.line([(X(u),Y(r)) for u,r in zip(t,v) if u>=70],fill=c,width=5 if c=='#ec8747' else 3)
    label(822,top-26,title,17,b=True)
label(930,150,'Air',18,'#d16b2c',True)
label(1004,150,'SLA case',18,'#147d85',True)
label(924,429,'Difference   /   case minus air',20,'#504a96',True)
label(1120,685,'Time from launch start  (ps)',18,a='mm')
im.save(root/'whole.png')
