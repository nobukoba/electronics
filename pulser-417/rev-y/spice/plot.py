from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
im=Image.new('RGB',(2400,1000),'white')
d=ImageDraw.Draw(im)
def label(x,y,s,size=16,c='#203446',a='lm'):
    d.text((2*x,2*y),str(s),fill=c,anchor=a,font=ImageFont.truetype('arial.ttf',size*2))
def line(arr,c,w=1):
    d.line([(2*x,2*y) for x,y in arr],fill=c,width=w*2)
label(36,34,'PP417   /   REV Y     •     50 ohm termination     •     ngspice',23)
for start,width,xmin,xmax,ymin,ymax,xt,yt,title in [(79,602,-3,13,-900,100,range(-2,14,2),range(-800,1,200),'Pulse (mV)   /   time from leading half-height (ns)'),(780,375,3.3,3.72,-840,-760,[3.3,3.4,3.5,3.6,3.7],range(-840,-759,20),'Peak (mV)   /   FWHM (ns)   •   36 trials each')]:
    X=lambda x:start+width*(x-xmin)/(xmax-xmin)
    Y=lambda y:402-284*(y-ymin)/(ymax-ymin)
    label(start,87,title,17)
    for x in xt:
        line([(X(x),118),(X(x),402)],'#e2e9ee')
        label(X(x),422,x,14,a='mm')
    for y in yt:
        line([(start,Y(y)),(start+width,Y(y))],'#aebaca' if y in [-800,0] else '#e2e9ee')
        label(start-10,Y(y),y,14,a='rm')
    for j,(f,c,name) in enumerate([('../../rev-v/spice/shared.csv','#728295','PM4 reference'),('saveY560.csv','#007f80','Standard'),('saveDual.csv','#d65c21','Dual')]):
        if start==79:
            label(82+j*202,468,name,18,c)
            x,y=np.loadtxt(p/f,delimiter=',',skiprows=1,usecols=(0,1)).T
            k=np.where(y<y.min()/2)[0][0]
            x-=np.interp(-y.min()/2,-y[k-1:k+1],x[k-1:k+1])
            pts=[(X(t),Y(v)) for t,v in zip(x,y) if xmin<=t<=xmax]
            if j:line(pts,c,2)
            else:
                for i in range(0,len(pts),26):line(pts[i:i+15],c,3)
        elif j:
            for r in np.genfromtxt(p/['','corners.csv','dual.csv'][j],delimiter=',',names=True)[-36:]:
                x,y=2*X(r['width_ns']),2*Y(-r['peak_mV'])
                d.ellipse((x-7,y-7,x+7,y+7),fill=c,outline='white')
im.resize((1200,500),Image.Resampling.LANCZOS).save(p/'rev-y.png')
