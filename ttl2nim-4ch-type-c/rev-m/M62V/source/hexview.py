from confirm import *
from PIL import Image,ImageDraw,ImageFont
from math import sqrt,cos,sin,pi
im=Image.new('RGB',(2200,1000),'#f4f7fa');d=ImageDraw.Draw(im)
def label(x,y,t,h=40,col='#1b3547'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',h),fill=col,anchor='mm')
label(1100,74,'M62V   /   H1    M3スペーサーと製造用シルク',52)
for i,t in enumerate(['表面シルク','対辺 5.50 mm の金具を重ねた図','裏面シルク']):
 cx=370+730*i
 def p(x,y):return cx+(x-4)*74*(-1 if i==2 else 1),490-(y-58.6)*74
 def poly(s,c):d.polygon([p(*q) for q in s.exterior.coords],fill=c)
 poly(sh.box(0,54.6,8,62.6),'#15523f')
 if i==1:
  d.polygon([p(4+5.5/sqrt(3)*cos(pi/6+j*pi/3),58.6+5.5/sqrt(3)*sin(pi/6+j*pi/3)) for j in range(6)],fill='#a5b6be')
 for v in vias:
  if v.distance(sh.Point(4,58.6))<4:poly(v.buffer(.15),'#122632')
 poly(sh.Point(4,58.6).buffer(1.7,quad_segs=64),'#f4f7fa')
 for seg in strokes('gbo' if i==2 else 'gto'):
  if seg.distance(sh.Point(4,58.6))<3.4:poly(seg.buffer(.09),'white')
 label(cx,858,t,36)
label(1100,944,'Ø3.40 mm   /   白線の中心で対辺 5.50 mm   /   線幅 0.18 mm   /   銅箔禁止半径 3.80 mm',32)
im.resize((1650,750),Image.Resampling.LANCZOS).save('hex.png')
im.resize((660,300),Image.Resampling.LANCZOS).save('hex-small.png')
