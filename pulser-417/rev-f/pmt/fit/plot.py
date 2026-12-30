from fit import *
from PIL import Image, ImageDraw, ImageFont
s=Image.new('RGB',(2250,1200),'#0f1e30')
d=ImageDraw.Draw(s)
white='#ecf1fc'
muted='#adc2da'
green='#4ee5bf'
orange='#ffae66'
def label(x,y,t,n=29,c=white,a='lm'):
    for f in ['C:/Windows/Fonts/arial.ttf','DejaVuSans.ttf']:
        try: font=ImageFont.truetype(f,n);break
        except OSError:font=ImageFont.load_default()
    d.text((x,y),t,font=font,fill=c,anchor=a)
def load(n):return np.loadtxt(D/(n+'.csv'),delimiter=',',skiprows=1).T
label(110,80,'PP417   /   PMT test pulse',54)
label(2140,80,'ngspice     |     50 ohms     |     825 candidates',33,muted,'rm')
label(110,205,'Pulse shape at 3 V',38)
label(1465,205,'Battery sensitivity',38)
def axes(l,w,low,high,ticks,mini,maxi,ys):
    X=lambda x:l+w*(x-low)/(high-low)
    Y=lambda y:950-575*(y-mini)/(maxi-mini)
    for x in ticks:
        d.line((X(x),375,X(x),950),fill='#324762',width=2)
        label(X(x),991,str(x),28,muted,'mm')
    for y in ys:
        d.line((l,Y(y),l+w,Y(y)),fill='#324762',width=2)
        label(l-17,Y(y),str(y),28,muted,'rm')
    return X,Y
x,t,b,o,lo,hi=load('profiles')
X,Y=axes(155,1150,-3,15,range(-3,16,3),-120,10,range(-120,1,20))
for i,(v,name,color) in enumerate([(b,'Before',orange),(t,'Target model',white),(o,'Optimized',green)]):
    L=155+335*i
    d.line((L,285,L+65,285),fill=color,width=6)
    label(L+84,285,name,30,color)
    d.line([(X(j),Y(k)) for j,k in zip(x,v)],fill=color,width=6)
label(155,340,'mV',26,muted)
label(1305,1050,'Time from leading half-height (ns)',30,muted,'rm')
label(1465,285,'Swing from baseline  /  mV',30,muted)
X,Y=axes(1530,610,2.7,3.2,[2.7,2.8,2.9,3,3.1,3.2],85,110,[85,90,95,100,105,110])
with (D/'mixed.csv').open() as f:
    for row in csv.DictReader(f):
        px,py=X(float(row['BAT'])),Y(float(row['swing_mV']))
        d.ellipse((px-3,py-3,px+3,py+3),fill='#5481ae')
v,amp,*_=load('battery')
d.line([(X(a),Y(b)) for a,b in zip(v,amp)],fill=green,width=6)
label(2140,1050,'Battery voltage (V)',30,muted,'rm')
label(110,1130,'Simulated only. Each dot represents one random combination of battery voltage and passive component values.',30,muted)
s.resize((1500,800),Image.Resampling.LANCZOS).save(D/'comparison.png')
