from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
root=Path(__file__).resolve().parents[1]/'timing/Y2/audit'
im=Image.new('RGB',(2220,1130),'#f4f7fa')
d=ImageDraw.Draw(im)
ink='#122c48'
def text(x,y,s,n=15,c=ink,b=False,a='lm'):
    d.text((2*x,2*y),s,fill=c,font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',n*2),anchor=a)
def panel(x,w,xt,yt,title,caption,curves,flag=False):
    X=lambda t:round((x+(t-xt[0])*w/(xt[-1]-xt[0]))*2)
    Y=lambda v:round((445-(v-yt[0])*265/(yt[-1]-yt[0]))*2)
    text(x,103,title,19,b=True)
    text(x,133,caption,14)
    d.rectangle((2*x,360,2*(x+w),890),'white')
    if not flag:d.rectangle((2*x,Y(2),2*(x+w),Y(-2)),'#d6f2e9')
    else:d.rectangle((2*x,Y(-10),2*(x+w),890),'#fce5df')
    for t in xt:
        d.line((X(t),360,X(t),890),'#e3e9f0',2)
        text(X(t)/2,464,str(t),14,a='mm')
    for v in yt:
        d.line((2*x,Y(v),2*(x+w),Y(v)),'#ab3329' if flag and v==-10 else '#ccd7e1',2)
        text(x-8,Y(v)/2,str(v),14,a='rm')
    for i,(file,label,c) in enumerate(curves):
        u,v=np.loadtxt(root/(file+'.csv'),delimiter=',',skiprows=1).T
        if not flag:v+=.740269
        pts=[(X(a),Y(min(yt[-1],max(yt[0],b)))) for a,b in zip(u,v) if xt[0]<=a<=xt[-1] and yt[0]<=b<=yt[-1]]
        d.line(pts,c,5)
        text(x+i*210,160,label,15,c,True)
    text(x+w/2,500,'Time from pulse peak (ns)',15,a='mm')
text(55,42,'PP417    /    Rev Y2     +     Receiver waveforms from ngspice',24,b=True)
blue='#1559b1'
orange='#ce5123'
panel(70,440,[25,30,35,40,45,50,55],[-8,-4,-2,0,2,4,8,12,14],'Tail relative to baseline (mV)','25 C     /     50 ohm line and receiver     /     5 pF     /     +/-2 mV band',
      [('0.2-45','3 m cable',orange),('0.2-9','1 m cable',blue)])
panel(620,440,[24,24.1,24.2,24.3,24.4],[-10.2,-10,-9.8,-9.6,-9.4,-9.2,-9,-8.8,-8.6,-8.4],'Second dip vs. SHIELD (mV)','0 C     /     2.5 m     /     52 to 48 ohm     /     MC 28     /     2 ps Gear',
      [('edge-0.2-2-gear','0.20 mm mesh',blue),('edge-0.25-2-gear','0.25 mm mesh',orange)],True)
text(55,540,'Left: 0.20 mm mesh.     Right: zoom around the local minimum. The red region is below the -10 mV threshold.',14)
im.resize((1110,565),Image.Resampling.LANCZOS).save(root/'audit.png')
