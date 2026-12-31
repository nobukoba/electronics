from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import sys
use15='--15' in sys.argv
d=Path(__file__).resolve().parents[1]/'timing/Y3'
im=Image.new('RGB',(1200,555),'#f5f8fa')
g=ImageDraw.Draw(im)
def txt(x,y,t,size=16,color='#17304b',align='la'):
    try:f=ImageFont.truetype('arial.ttf',size)
    except OSError:f=ImageFont.load_default(size=size)
    g.text((x,y),t,font=f,fill=color,anchor=align)
txt(45,22,'PP417   /   3 m coax     50 ohm     5 pF     25 C',27)
for i,(title,xs,ys) in enumerate([
    ('Main pulse   /   mV from baseline',range(-4,13,4),range(-900,101,200)),
    ('Afterpulse   /   mV to shield',range(22,55,4),range(-10,16,5))]):
    a=85+585*i
    txt(a,88,title,21)
    X=lambda t:a+480*(t-xs[0])/(xs[-1]-xs[0])
    Y=lambda v:444-310*(v-ys[0])/(ys[-1]-ys[0])
    g.rectangle((a,134,a+480,444),'white')
    for x in xs:
        g.line((X(x),134,X(x),444),'#dde6e9')
        txt(X(x),453,str(x),16,align='ma')
    for y in ys:
        g.line((a,Y(y),a+480,Y(y)),'#bf3253' if i and y==-5 else '#ccd9df',2)
        txt(a-10,Y(y),str(y),16,align='rm')
    for name,col in [('Y2/audit','#ad6226'),('Y3','#007b89')]:
        t,v=np.loadtxt(d.parent/name/('0.2-15-45.csv' if use15 and name=='Y3' else '0.2-45.csv'),delimiter=',',skiprows=1).T
        if not i:v-=v[0]
        keep=(t>=xs[0])&(t<=xs[-1])
        g.line(list(zip(X(t[keep]),Y(v[keep]))),col,4)
    txt(a+240,492,'Time from pulse minimum (ns)',17,align='ma')
txt(770,29,'Y2',21,'#ad6226')
txt(842,29,'Y3 15R' if use15 else 'Y3',21,'#007b89')
txt(960,29,'-5 mV limit',21,'#bf3253')
txt(45,529,'ngspice  /  0.20 mm EM mesh  /  nominal, simulated',15)
im.save(d/('R13-15/wave.png' if use15 else 'wave.png'))
