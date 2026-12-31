import csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
im=Image.new('RGB',(2400,1660),'white')
d=ImageDraw.Draw(im)
def label(x,y,s,size=16,c='#203446',a='lm'):
    d.text((2*x,2*y),str(s),fill=c,anchor=a,font=ImageFont.truetype('arial.ttf',size*2))
def line(arr,c,w=1):
    d.line([(2*x,2*y) for x,y in arr],fill=c,width=w*2)
with (p/'cable.csv').open() as f:
    rows=list(csv.DictReader(f))
with np.load(p/'cable-traces.npz') as data:
    t=data['ns']
    traces={int(k[4:]):data[k] for k in data.files if k.startswith('case')}
def match(r,**kw):
    return all(r[k]==str(v) for k,v in kw.items())
def trace(**kw):
    y,=[a for i,a in traces.items() if match(rows[i],**kw)]
    return y
assert len(rows)==72 and len(traces)==12
label(42,34,'PP417   /   Rev Y      •      Reflections at the receiver      •      ngspice',23)
for left,variant in ((72,'Standard'),(662,'Dual')):
    for row in range(2):
        if row==0:
            series=[trace(variant=variant,length_m=3,series='load',load_ohm=r) for r in (48,50,52)]
            tags=['48 ohm','50 ohm','52 ohm']
            title='3 m cable, varying load'
            lo,hi,dx,bot,top,dy=20,50,5,-45,30,10
        else:
            series=[trace(variant=variant,length_m=1,series='load',load_ohm=50)]
            series.extend(trace(variant=variant,series='input',input_pF=c) for c in (3,10))
            tags=['0 pF','3 pF','10 pF']
            title='1 m cable, 50 ohm + parallel capacitance'
            lo,hi,dx,bot,top,dy=8,24,2,-85,75,20
        off=row*382
        X=lambda x:left+(x-lo)*500/(hi-lo)
        Y=lambda y:off+365-(y-bot)*230/(top-bot)
        label(left,84+off,variant+'  /  '+title+'  (mV)',17)
        for x in range(lo,hi+1,dx):
            line([(X(x),135+off),(X(x),365+off)],'#e3e9ee')
            label(X(x),383+off,x,15,a='mm')
        for y in range((bot//dy+1)*dy,top,dy):
            line([(left,Y(y)),(left+500,Y(y))],'#91a4b0' if y==0 else '#e3e9ee')
            label(left-8,Y(y),y,14,a='rm')
        label(left+250,412+off,'Time after peak (ns)',16,a='mm')
        for i,(a,c) in enumerate(zip(series,('#006c9d','#6a7984','#d75729'))):
            tag=left+62+150*i
            line([(tag,112+off),(tag+24,112+off)],c,3)
            label(tag+32,112+off,tags[i],15,c)
            q=(t>=lo)&(t<=hi)
            assert min(a[q])>bot and max(a[q])<top,(min(a[q]),max(a[q]))
            line([(X(x),Y(y)) for x,y in zip(t[q],a[q])],c,2)
im.resize((1200,830),Image.Resampling.LANCZOS).save(p/'cable.png')
