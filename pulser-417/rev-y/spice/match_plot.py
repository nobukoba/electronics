from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,numpy as np
root=Path(__file__).resolve().parents[1]/'timing'
dst=root/'match/Y1M'
im=Image.new('RGB',(2400,1300),'#f8fafb')
d=ImageDraw.Draw(im)
ink='#16354c';old='#bd502e';new='#00766e'
def label(x,y,text,size=18,color=ink,b=False,anchor='lm'):
    d.text((2*x,2*y),str(text),fill=color,font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',size*2),anchor=anchor)
def line(points,c,w=1):d.line([(2*x,2*y) for x,y in points],fill=c,width=2*w)
label(48,46,'PP417    /    1 m coaxial cable     +     50 ohm load     +     2 pF',27,ink,True)
label(48,86,'ngspice   |   SMA output   |   3.0 V cell   |   25 C   |   no hysteresis   |   time aligned to negative peak')
for x,title,xlo,xhi,ylo,yhi,dy in [(94,'Pulse (mV)',-4,16,-850,50,200),(683,'Recovery (mV)',6,26,-25,25,10)]:
    label(x,150,title,23,ink,True)
    X=lambda v:x+445*(v-xlo)/(xhi-xlo)
    Y=lambda v:180+300*(yhi-v)/(yhi-ylo)
    for y in range(-800 if xlo<0 else -20,1 if xlo<0 else 21,dy):
        label(x-12,Y(y),y,16,anchor='rm')
        line([(x,Y(y)),(x+445,Y(y))],'#cddce1')
    for a in range(xlo,xhi+1,4):
        label(X(a),505,a,16,anchor='mm')
        line([(X(a),180),(X(a),480)],'#e1e9ed')
    if xlo>0:
        for u in range(x,x+440,12):line([(u,Y(-10)),(u+6,Y(-10))],ink,2)
        label(x+310,Y(-10)+20,'-10 mV',17,ink,True)
    for folder,color in [(root/'tests',old),(dst,new)]:
        t,v=np.loadtxt(folder/'wave-1m-2p.csv',delimiter=',',skiprows=1).T
        mask=(t>=xlo)&(t<=xhi)&(v>=ylo)&(v<=yhi)
        line(list(zip(X(t[mask]),Y(v[mask]))),color,3)
    label(x+222,540,'Time from peak (ns)',17,anchor='mm')
label(95,601,'Y1K    -793.8 mV    /    1 extra crossing',21,old,True)
label(680,601,'Y1M    -798.8 mV    /    no extra crossing',21,new,True)
im.resize((1200,650),Image.Resampling.LANCZOS).save(dst/'comparison.png')
