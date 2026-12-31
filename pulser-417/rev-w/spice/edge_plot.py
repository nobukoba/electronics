from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
base=Path(__file__).resolve().parent
x,a,b,c,d,e,f=np.loadtxt(base/'edge.csv',delimiter=',',skiprows=1).T
im=Image.new('RGB',(2080,960),'white')
g=ImageDraw.Draw(im)
def txt(x,y,s,size=15,color='#173151',anchor='lm'):
    g.text((2*x,2*y),s,fill=color,font=ImageFont.truetype('arial.ttf',2*size),anchor=anchor)
def line(p,col,w=1):
    g.line([(round(i*2),round(j*2)) for i,j in p],col,2*w,joint='curve')
txt(30,30,'PP417    /    Leading edge near the threshold',24)
txt(1010,30,'50 ohm    |    1 m coax    |    2 ps step',16,anchor='rm')
for col,(title,series) in enumerate([('No added bandwidth limit',[a,c]),('1 GHz receiver model',[b,d])]):
    ox=68+col*510
    X=lambda t:ox+(t+2.05)*1050
    Y=lambda v:132-v*4
    txt(ox,87,title,19)
    for v in (0,-10,-20,-25,-30,-40,-50,-60):
        if v==-25:
            for i in range(0,420,10):line([(ox+i,Y(v)),(ox+i+5,Y(v))],'#b44049',1)
        else:line([(ox,Y(v)),(ox+420,Y(v))],'#d4e0e8')
        txt(ox-9,Y(v),str(v),13,'#b44049' if v==-25 else '#254260','rm')
    for t in np.linspace(-2.05,-1.65,5):
        line([(X(t),132),(X(t),372)],'#d4e0e8')
        txt(X(t),393,f'{t:.2f}',14,anchor='mm')
    for y,k in zip(series,('#0c7686','#cd7920')):
        line([(X(t),Y(v)) for t,v in zip(x,y) if -2.05<=t<=-1.65 and -60<=v<=1],k,3)
txt(16,110,'mV',13)
txt(520,424,'Time relative to the unfiltered negative peak (ns)',16,anchor='mm')
for i,k,s in [(150,'#0c7686','Rev W'),(385,'#cd7920','R9 and L2 swapped'),(730,'#b44049','-25 mV threshold')]:
    line([(i,457),(i+34,457)],k,3)
    txt(i+43,457,s)
im.resize((1040,480),Image.Resampling.LANCZOS).save(base/'edge.png')
