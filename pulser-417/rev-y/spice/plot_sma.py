"""Make a compact comparison. Align pulses only for viewing."""
from fit_sma import *
from PIL import Image,ImageDraw,ImageFont
h=sys.argv[1] if len(sys.argv)>1 else '0.16'
f,s=read(h)
ac=np.loadtxt(here/f'ac{h}.csv',delimiter=',',skiprows=1)
sim=ac[:,1:].copy().view(complex).reshape(-1,2,2)
img=Image.new('RGB',(2800,1640),'#f7f9fb')
d=ImageDraw.Draw(img)
ink='#16344a';green='#008078';rust='#c7642e';gray='#66788a'
def txt(x,y,t,size=18,c=ink,b=False,anchor='lm'):
    d.text((2*x,2*y),str(t),font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',2*size),fill=c,anchor=anchor)
def line(p,c,width=2):
    d.line([(2*x,2*y) for x,y in p],fill=c,width=width*2)
def graph(x,y,title,xt,yt,sets):
    txt(x,y,title,21,b=True)
    w=530;top=y+30;bottom=y+244
    X=lambda v:x+w*(v-xt[0])/(xt[-1]-xt[0])
    Y=lambda v:bottom-(bottom-top)*(v-yt[0])/(yt[-1]-yt[0])
    for j in xt:
        line([(X(j),top),(X(j),bottom)],'#d9e2e9',1)
        txt(X(j),bottom+19,j,16,anchor='mm')
    for j in yt:
        line([(x,Y(j)),(x+w,Y(j))],'#94acba' if not j else '#d9e2e9',1)
        txt(x-10,Y(j),j,16,anchor='rm')
    for a,b,c,dash in sets:
        pts=[(X(i),Y(j)) for i,j in zip(a,b) if xt[0]<=i<=xt[-1] and yt[0]<=j<=yt[-1]]
        if dash:
            for j in range(0,len(pts)-1,dash):line(pts[j:j+dash//2+1],c,2)
        else:line(pts,c,3)
txt(46,46,'PP417     /     SMA     /     50 ohm   +   1 m',32,b=True)
txt(1350,45,'Rev Y    |    '+h+' mm FDTD    |    simulation',22,anchor='rm')
txt(95,98,'EM extraction',19,rust,True)
txt(295,98,'ngspice AC',19,green,True)
txt(775,98,'Original model',19,rust,True)
txt(990,98,'EM fit',19,green,True)
def db(a):return 20*np.log10(np.maximum(1e-10,abs(a)))
graph(98,146,'Input reflection    /    S11 (dB)  vs  GHz',[0,.5,1,1.5,2,2.5,3],[-70,-60,-50,-40,-30,-20,-10,0],[(ac[:,0]/1e9,db(sim[:,0,0]),green,0),(f/1e9,db(s[:,0,0]),rust,10)])
graph(98,477,'Forward transmission    /    S21 phase (deg)  vs  GHz',[0,.5,1,1.5,2,2.5,3],[-200,-160,-120,-80,-40,0],[(ac[:,0]/1e9,np.unwrap(np.angle(sim[:,1,0]))*180/np.pi,green,0),(f/1e9,np.unwrap(np.angle(s[:,1,0]))*180/np.pi,rust,10)])
def traces():
    return [(*np.loadtxt(here/f'wave{k}-fine.csv',delimiter=',',skiprows=1).T,c,r) for k,c,r in [(h,green,0),('old',rust,52)]]
graph(790,146,'Pulse    /    mV  vs  ns from peak',[-4,-2,0,2,4,6,8,10],[-900,-750,-600,-450,-300,-150,0,150],traces())
graph(790,477,'Secondary pulse    /    mV  vs  ns from peak',[15,20,25,30,35,40,45,50],[-12,-9,-6,-3,0,3,6,9],traces())
txt(98,785,'Port 1: C7 pad     /     Port 2: SMA     /     Time traces aligned at each minimum. Dashed lines may overlap.',17,gray)
img.resize((1400,820),Image.Resampling.LANCZOS).save(here/'linked.png')
