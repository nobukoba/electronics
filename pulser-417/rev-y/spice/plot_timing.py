from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
im=Image.new('RGB',(2640,1250),'#f7fafb');d=ImageDraw.Draw(im)
ink='#143749';teal='#007e7c';red='#c2582c'
def text(x,y,s,n=18,c=ink,b=False,a='lm'):
    d.text((2*x,2*y),str(s),font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',2*n),fill=c,anchor=a)
def line(pts,c,w=2):
    d.line([(2*x,2*y) for x,y in pts],fill=c,width=w*2)
text(45,49,'PP417    /    Output timing',34,b=True)
text(1260,49,'1 m coax     /     50 ohm     /     ngspice + 3D EM',22,a='rm')
for x,c,s in [(46,red,'Rev Y    /    1k, 22 pF, 22k'),(395,teal,'Y1K   /   560 ohm, 10 pF, 22k'),(795,'#7352a6','Y1   /   560 ohm, 10 pF, 47k')]:
    line([(x,106),(x+38,106)],c,4)
    text(x+50,106,s,20,c,True)
text(1260,106,'R2, C2, R7',18,a='rm')
series=[(np.loadtxt(root/('trace'+name+'.csv'),delimiter=',',skiprows=1).T,c) for name,c in [('Y1','#7352a6'),('22000fine',teal),('Original',red)]]
def panel(l,title,xt,yt):
    X=lambda x:l+520*(x-xt[0])/(xt[-1]-xt[0])
    Y=lambda y:510-295*(y-yt[0])/(yt[-1]-yt[0])
    text(l,170,title,23,b=True)
    for x in xt:
        line([(X(x),215),(X(x),510)],'#dce5eb',1)
        text(X(x),536,x,17,a='mm')
    for y in yt:
        line([(l,Y(y)),(l+520,Y(y))],'#96afbe' if y==0 else '#dce5eb',1)
        text(l-12,Y(y),y,17,a='rm')
    if l>600:
        for i in range(0,520,14):line([(l+i,Y(-5)),(l+i+7,Y(-5))],'#748894',1)
        text(l+512,Y(-5)-16,'-5 mV',16,'#50626c',False,'rm')
    for (t,v),c in series:
        q=np.where((t>=xt[0])&(t<=xt[-1])&(v>=yt[0])&(v<=yt[-1]))[0]
        for r in np.split(q,np.where(np.diff(q)>1)[0]+1):
            if len(r)<2:continue
            pts=list(zip(X(t[r]),Y(v[r])))
            if l<600 and c==red:
                for i in range(0,len(pts)-1,48):line(pts[i:i+24],c,2)
            else:line(pts,c,3)
    text(l+260,585,'Time from negative peak  (ns)',18,a='mm')
panel(85,'Main pulse   /   mV',[-4,-2,0,2,4,6,8,10],[-900,-750,-600,-450,-300,-150,0,150])
panel(740,'Recovery and secondary pulse   /   mV',[10,15,20,25,30,35,40,45,50],[-25,-20,-15,-10,-5,0,5,10])
im.resize((1320,625),Image.Resampling.LANCZOS).save(root.parent/'timing/comparison.png')
