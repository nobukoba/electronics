"""Matched presentation of the two horizontal H-field slices, Pillow + NumPy."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
im=Image.new('RGB',(1480,920),'#f0f4f6')
draw=ImageDraw.Draw(im)
def txt(x,y,s,size,b=False,col='#19354d',anchor='lt'):
 font=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',size)
 draw.text((x,y),s,font=font,fill=col,anchor=anchor)
def rgb(v):
 p=np.array([list(bytes.fromhex(s)) for s in ['08132c','274070','008b98','70cb93','f4d055','fff4dc']])
 idx=np.clip((v+100)/20,0,5)
 return np.stack([np.interp(idx,np.arange(6),u) for u in p.T],axis=-1).astype('uint8')
txt(42,32,'MGR  +  MG57    ｜    IN3を励振したときの磁界',34,True)
txt(42,91,'LEMO中心の近く（基板上面から3.3 mm）　　上がUSB側　　ポート5から入力、他のポートは50 Ω終端',20)
for i in [0,1]:
 d=np.load('map'+str(i)+'.npz')
 assert abs(float(d['z'])-3.3)<.01
 grid=d['db']
 def near(x,a,b,n):
  return abs(x[:,None]-np.linspace(a,b,n)[None,:]).argmin(axis=0)
 v=grid[near(d['x'],-7,51,612)[:,None],near(d['y'],-4,54,612)].T
 x=88+725*i
 txt(x,142,('1.00 GHz','3.44 GHz')[i],25,True)
 im.paste(Image.fromarray(rgb(v)),(x,188))
 for k in range(4):
  y=188+round((16+10*k)*611/58)
  txt(x-9,y,'IN'+str(k+1),18,k==2,'#b44923' if k==2 else '#17354a','rm')
  txt(x+9+612,y,'OUT'+str(k+1),17,False,'#17354a','lm')
im.paste(Image.fromarray(rgb(np.linspace(-100,0,460)[None,:].repeat(16,axis=0))),(88,836))
for p in [0,25,50,75,100]:txt(88+round(4.59*p),864,str(p-100),17,False,'#17354a','mt')
txt(580,833,'各周波数の空間最大値を 0 dB とした相対値。絶対強度は比較できません。',19)
txt(580,869,'表示用の計算は52,000ステップ。結合量は長時間計算の表を参照。',18)
im.save('field.png')
im.resize((740,460)).save('preview.png')
