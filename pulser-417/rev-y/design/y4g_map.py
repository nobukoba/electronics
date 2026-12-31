"""Bottom-view dimensioned probing chart, from the generated component coordinates."""
import csv,os,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
wd=Path(os.environ['Y3_WORK'])
sys.path.insert(0,str(wd/'design'))
from parts import parts,catalog,dnp,padlist,holes
dst=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
im=Image.new('RGB',(1440,1040),'#f6f8fc')
g=ImageDraw.Draw(im)
def txt(x,y,s,n,c='#153047',a='mm',bold=True):
    g.text((x,y),s,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',n),fill=c,anchor=a)
def pos(x,y):return 205+x*33,122+y*33
def box(x,y,w,h,c):
    X,Y=pos(x,y)
    g.rounded_rectangle((X-w*16.5,Y-h*16.5,X+w*16.5,Y+h*16.5),4,fill=c)
def dot(x,y,r,c):g.ellipse((x-r,y-r,x+r,y+r),fill=c)
txt(50,44,'PP417   /   Y4G     +     PROBE MAP',28,a='lm')
txt(1390,44,'BOTTOM VIEW     |     J1 RIGHT     |     SW1 DOWN',21,a='rm')
txt(720,87,'31.15 x 25.50 mm     /     Pad diameters in mm',19,bold=False)
box(15.575,12.75,31.15,25.5,'#dce9ed')
for x,y in holes:dot(*pos(31.15-x,y),37,'#f6f8fc')
for ref,(k,ns,X,Y,a) in parts.items():
    if ref in dnp or ref in ('BT1','J1'):continue
    x=31.15-X
    w,h={'TLV803S':(1.4,2.85),'npn':(1.4,2.85),'and2':(1.4,2.05),'gate':(1.6,2.8),'ldo':(1.6,2.8),'MSK12C02':(6.8,2.8),'15R':(1,.5),'47R':(1,.5),'10u':(2,1.25)}.get(k,(1.6,.8))
    if abs(a)==90:w,h=h,w
    for dx,dy,pw,ph,*_ in padlist(catalog[k][3]):
        if abs(a)==90:dx,dy,pw,ph=dy,-dx,ph,pw
        elif a==180:dx,dy=-dx,-dy
        box(x-dx,Y+dy,pw,ph,'#aabfc9')
    box(x,Y,w,h,'#526e80')
    if ref.startswith(('U','Q','SW')):txt(*pos(x,Y),ref,18,'white')
box(29.25,12.4,3.8,6.4,'#bbcdd5')
txt(*pos(29.25,12.4),'J1',22)
with (dst/'probes.csv').open() as f:data={int(j[2:]):(net,float(x),float(y),float(d)) for j,net,x,y,d in list(csv.reader(f))[1:]}
locations={5:206,7:300,8:375,6:475,2:599,3:690,4:797,12:399,10:599,9:705,11:805,1:914}
for i,(net,x,y,d) in data.items():
    X,Y=pos(x,y);ly=locations[i]
    left=i in (5,7,8,6,2,3,4)
    col='#bc490c' if i>=10 else '#12577c'
    edge=192 if left else 1248
    end=174 if left else 1266
    sx=176 if left else 1264
    bend={3:[(463,675)],11:[(756,764),(953,764)]}.get(i,[])
    g.line([(X,Y),*bend,(edge,ly),(end,ly)],col,3)
    txt(sx,ly-17,'TP%d  %s'%(i,net),21,col,'rm' if left else 'lm')
    txt(sx,ly+18,'D %.2f'%d,17,col,'rm' if left else 'lm',False)
for i,(net,x,y,d) in data.items():
    X,Y=pos(x,y)
    dot(X,Y,d*16.5+3,'#fff')
    dot(X,Y,d*16.5,'#d05711' if i>=10 else '#12577c')
    dot(X,Y,3,'#fff')
txt(720,1000,'Orange = relocated     |     G = GND     |     11 = VIN     |     B = BASE     |     Components shown schematically',19,bold=False)
im.save(dst/'probe-map.png')
