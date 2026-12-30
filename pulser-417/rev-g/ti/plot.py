from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
x,y,_,old,new,_=np.loadtxt(D/'profiles.csv',delimiter=',',skiprows=1).T
im=Image.new('RGB',(1920,1070),'#101e30')
d=ImageDraw.Draw(im)
def text(x,y,s,n=30,col='#e9f2fc',a='lm'):
    for font in ['C:/Windows/Fonts/arial.ttf','DejaVuSans.ttf']:
        try:f=ImageFont.truetype(font,n);break
        except OSError:f=ImageFont.load_default()
    d.text((x,y),s,font=f,fill=col,anchor=a)
X=lambda u:165+(u+3)*91
Y=lambda v:287-v*5.6
text(103,75,'Plastic scintillator + R9800 PMT',56)
text(1800,75,'3 V   /   50 ohms   /   3 pF stray',33,'#a5bad2','rm')
for j in range(-3,16):
    d.line((X(j),230,X(j),903),fill='#304963',width=2)
    text(X(j),940,str(j),27,'#a5bad2','mm')
for j in range(0,-111,-20):
    d.line((165,Y(j),1803,Y(j)),fill='#3b5269',width=2)
    text(139,Y(j),str(j),27,'#a5bad2','rm')
for w,n,c,L in [(old,'TI   /   G   8.2 pF','#f0a254',780),(new,'TI   /   H   18 pF','#53dbbb',1300),(y,'PM4 data (scaled)','#f5f7ff',165)]:
    d.line((L,174,L+60,174),fill=c,width=6)
    text(L+80,174,n,36,c)
    d.line([(X(t),Y(v)) for t,v in zip(x,w)],fill=c,width=4 if L==165 else 8)
text(115,223,'mV',26)
text(1800,1010,'Time from leading half-height (ns)',27,'#a5bad2','rm')
text(100,1010,'PM4 digitized from Wieczorek et al. (2017), Fig. 9, CC BY 4.0    /    Other curves simulated',25,'#a5bad2')
im.resize((1440,803),Image.Resampling.LANCZOS).save(D/'comparison.png')
