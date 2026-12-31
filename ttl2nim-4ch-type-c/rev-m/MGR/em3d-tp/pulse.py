"""Plot the CH3 waveform for all four lines switching, 5 V and 1 m."""
import linked as l
from PIL import Image,ImageDraw,ImageFont
import numpy as np
data=[]
args=list(l.cases())[11]
report=list(l.run(l.readS('MGR-TP-s16p.zip'),*args,record=data))
print(report[2])
t,p,i,o=data[0]
v=o[:,2]
np.savetxt('pulse.csv',np.c_[t,p,i[:,2],v][600:3201:2],delimiter=',',fmt='%.8g',header='ns,source_V,IN3_pad_V,OUT3_V',comments='')
im=Image.new('RGB',(1560,914),'#eff4f8')
d=ImageDraw.Draw(im)
def label(x,y,s,sz=23,c='#18334a',a='lm',b=False):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',sz),fill=c,anchor=a)
label(64,63,'4 ch 同時駆動   ｜   CH3 の受信波形',39,b=True)
label(66,126,'5 V 給電     /     入出力 各 1 m     /     50 Ω + 2 pF 終端     /     入力の平坦部 1 ns     /     解析値',25)
X=lambda a:155+(a-6)*54
for top,lo,hi,dy,values in [(243,-.5,4,.5,[(p,'#6c7b90'),(i[:,2],'#047169')]),(569,-1,.2,.2,[(v,'#165daf')])]:
    Y=lambda b:top+235*(hi-b)/(hi-lo)
    d.rectangle((155,top,1451,top+235),'white')
    for x in range(6,31,2):
        d.line((X(x),top,X(x),top+235),'#dce6ed',2)
        if lo==-1:label(X(x),835,str(x),21,a='mm')
    for y in np.arange(lo,hi+.01,dy):
        d.line((155,Y(y),1451,Y(y)),'#8298ab' if abs(y)<.01 else '#dce6ed',2)
        if lo==-1 or abs(y-round(y))<.01:label(126,Y(y),f'{y+.000001:.1f}',20,a='rm')
    for arr,color in values:
        d.line([(X(x),Y(y)) for x,y in zip(t,arr) if 6<=x<=30],color,5)
label(155,201,'送信源  (V)',25,'#6c7b90',b=True)
label(384,201,'IN3 基板側  (V)',25,'#047169',b=True)
label(155,527,'OUT3 受端  (V)',25,'#165daf',b=True)
label(1445,527,'先頭 %.3f ns     /     復帰 %.3f ns'%tuple(report[2][-3:-1]),24,a='rm')
for x in l.hits(v,-.4):
    d.ellipse((X(x)-7,Y(-.4)-7,X(x)+7,Y(-.4)+7),'#cd5211')
label(803,879,'時間  (ns)',22,a='mm')
im.save('pulse.png')
