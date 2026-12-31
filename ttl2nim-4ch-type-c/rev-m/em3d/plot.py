from pathlib import Path
import csv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import os,sys
root=Path(__file__).resolve().parent
def font(s,b=False):
 return ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',s)
ink='#132e42';muted='#506779';teal='#007b7d';orange='#c65220';blue='#526aa1'
def page(w,h,title,sub):
 global im,d
 im=Image.new('RGB',(w,h),'#f1f5f7');d=ImageDraw.Draw(im)
 label(55,42,title,34,ink,True);label(55,106,sub,21,muted)
def label(x,y,t,size=20,c=ink,b=False,anchor='lt'):d.text((x,y),str(t),fill=c,font=font(size,b),anchor=anchor)
page(1560,1080,'Rev M　｜　同じ面と反対面への結合','50 Ω終端　　10 MHz 刻み　　各グループ内の最大振幅　　受動モデル')
for i,(name,col) in enumerate(zip(['ケースあり','ケースなし','ケースあり・細分割'],[teal,orange,blue])):
 x=60+310*i;d.line((x,174,x+52,174),fill=col,width=5);label(x+65,162,name,22,col,True)
for j,src in enumerate([3,12]):
 for k in (0,1):
  ids=([1,2,5,6] if src==3 else [9,10,13,14]) if k==0 else (list(range(9,17)) if src==3 else list(range(1,9)))
  x=112+751*j;y=279+394*k;w=626;h=282
  label(x,y-52,('IN2 ケーブル側' if j==0 else 'OUT2 基板側')+' → '+('同じ面の隣接 ch' if k==0 else '反対面の全 ch'),23,ink,True)
  d.rectangle((x,y,x+w,y+h),fill='white')
  X=lambda i:x+w*i/500
  Y=lambda a:y+h*(-20-a)/100
  for tick in range(6):
   u=X(100*tick);v=Y(-20-20*tick)
   d.line((u,y,u,y+h),fill='#dbe5ea');d.line((x,v,x+w,v),fill='#dbe5ea')
   label(u,y+h+10,tick,17,muted,anchor='mt');label(x-10,v,-20-20*tick,17,muted,anchor='rm')
  for mode,col in [('bare',orange),('full',teal),('fine',blue)]:
   a=np.loadtxt(root/(mode+str(src)+'.csv'),skiprows=1,delimiter=',')
   vals=np.max(a[:,ids],axis=1)
   d.line([(X(i+1),Y(np.clip(b,-120,-20))) for i,b in enumerate(vals)],fill=col,width=3)
label(58,1023,'横軸　周波数 (GHz)　　 縦軸　結合 (dB)　　 ケースなしは樹脂、ねじ、ナットを除いた条件',20,muted)
im.save(root/'coupling.png')
page(1510,935,'Rev M　｜　IN2 励振時の磁界','端子中心を通る水平断面　　基板上面から約 3.5 mm　　左が IN、右が OUT、上が USB-C 側')
def palette(x):
 anchors=np.array([[7,19,34],[32,71,137],[0,142,165],[83,194,164],[255,204,80],[255,247,207]])
 return np.stack([np.interp(x,np.arange(6)*20-100,a) for a in anchors.T],axis=-1).astype(np.uint8)
for j,f in enumerate(['1 GHz','4 GHz']):
 a=np.load(root/('slice'+str(j)+'.npz'))
 x,y,v=a['x'],a['y'],a['v']
 cols=np.array([np.interp(np.linspace(-5.04,48.79,625),x,row) for row in v.T])
 grid=np.array([np.interp(np.linspace(-2.5,53,643),y,col) for col in cols.T]).T
 x0=60+j*729
 label(x0,157,f,24,ink,True)
 im.paste(Image.fromarray(palette(grid)),(x0,196))
im.paste(Image.fromarray(palette(np.tile(np.linspace(-100,0,420),(16,1)))),(60,863))
label(60,889,'−100 dB',16,muted);label(478,889,'0 dB',16,muted,anchor='rt')
label(519,861,'各周波数の全領域最大値を基準とした相対振幅。色の強さは絶対値を示しません。',19,muted)
im.save(root/'field.png')
