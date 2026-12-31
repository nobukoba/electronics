"""Illustrate equal peak, different crossing count at the receiver. Run with receiver.py inputs."""
import receiver as r
from pathlib import Path
import numpy as np
import json
from PIL import Image,ImageDraw,ImageFont
r.model=json.loads(Path('coax.json').read_text())
run=r.a.run
def capture(*args):
    global t,v
    data=run(*args)
    t=data[0]*1e9
    v=data[-1]
    return data
r.a.run=capture
im=Image.new('RGB',(1520,820),'white')
d=ImageDraw.Draw(im)
def label(x,y,s,size=24,col='#16334B'):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size),fill=col)
label(48,18,'Rev M    /    CH1     •     NIM receiver voltage',37)
label(48,78,'1 m input + 1 m output    |    50 ohm load + 2 pF    |    1 ns input edge (10–90%)    |    simulation')
X=lambda n:155+(n-10)*32
Y=lambda z:192-510*z
for n in range(10,51,5):
    d.line((X(n),140,X(n),662),fill='#DEE5EA',width=2)
    label(X(n)-13,672,str(n))
for z in (0,-.2,-.4,-.6,-.8):
    d.line((155,Y(z),1435,Y(z)),fill='#899CAC' if z==-.4 else '#DEE5EA',width=2)
    label(48,Y(z)-15,f'{z:.1f} V')
for j,(rs,color) in enumerate([(40,'#BF4C22'),(50,'#007675')]):
    rows=list(r.test(1.,1.,rs,2,3))
    events=r.crossings(t,v,-.4)
    assert len(events)==(4 if rs==40 else 2)
    d.line([(X(x),Y(y)) for x,y in zip(t,v) if 10<=x<=50],fill=color,width=4)
    for x in events:
        d.ellipse((X(x)-6,Y(-.4)-6,X(x)+6,Y(-.4)+6),fill=color)
    label(100+620*j,749,f'Source {rs} ohm    /    {len(events)} crossings at -0.4 V',28,color)
label(1280,707,'Time (ns)')
im.save('crossings.png')
