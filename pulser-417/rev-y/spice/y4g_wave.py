from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parents[1]/'timing/Y4/gnd/bottom-only'/('final' if '--gap020' in sys.argv else 'validation')
im=Image.new('RGB',(1200,555),'#f5f8fa')
g=ImageDraw.Draw(im)
def txt(x,y,t,size=16,color='#17304b',align='la'):
    try:f=ImageFont.truetype('arial.ttf',size)
    except OSError:f=ImageFont.load_default(size=size)
    g.text((x,y),t,font=f,fill=color,anchor=align)
txt(45,22,'PP417 Y4G    /    50 ohm     5 pF     25 C',27)
for i,(title,xs,ys) in enumerate([
    ('Main pulse   /   mV from baseline',range(-4,13,4),range(-900,101,200)),
    ('Recovery   /   mV to GND',range(10,59,6),range(-10,21,5))]):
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
    for name,col in [(9,'#ad6226'),(45,'#007b89')]:
        t,v=np.loadtxt(d/'fine'/f'local0.2-{name}.csv',delimiter=',',skiprows=1).T
        if not i:v-=v[0]
        keep=(t>=xs[0])&(t<=xs[-1])
        g.line(list(zip(X(t[keep]),Y(v[keep]))),col,4)
    txt(a+240,492,'Time from pulse minimum (ns)',17,align='ma')
txt(770,29,'1 m',21,'#ad6226')
txt(842,29,'3 m',21,'#007b89')
txt(960,29,'-5 mV limit',21,'#bf3253')
case='SMA 0.20 mm gap' if '--gap020' in sys.argv else 'vented SMA'
txt(45,529,f'ngspice  /  {case}    /    0.20 mm EM mesh  /  nominal, simulated',15)
im.save(d/'wave.png')
