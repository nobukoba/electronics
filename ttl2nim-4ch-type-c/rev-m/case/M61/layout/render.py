import json,math
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
a=json.load(open('layout.json'))
scale=25
bg='#f2f5f8';ink='#17334b';sub='#4f6575';mask='#07514a';gold='#f6ca72';orange='#a54416'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',n)
def text(x,y,s,n=25,c=ink,angle=0):
 if angle:
  u=Image.new('RGBA',(100,50));ImageDraw.Draw(u).text((50,25),s,anchor='mm',font=font(n),fill=c)
  u=u.rotate(90,expand=True);im.paste(u,(int(x-25),int(y-50)),u)
 else:d.text((x,y),s,font=font(n),fill=c,anchor='mm')
def pt(x,y):return (800+(x-24.75)*scale,243+y*scale)
def box(x,y,w,h,c,rad=0,o=None):d.rounded_rectangle([pt(x-w/2,y-h/2),pt(x+w/2,y+h/2)],rad*scale,fill=c,outline=o,width=2)
def t(x,y,s,n=20,c='white',angle=0):text(*pt(x,y),s,n,c,angle)
for copper in [0,1]:
 im=Image.new('RGB',(1600,1760),bg);d=ImageDraw.Draw(im)
 text(800,56,'M61A    /    '+('表面の配線とパッド' if copper else '部品配置案　　USB-C ＋ DC 5.5 × 2.1 mm'),42)
 text(800,125,'49.50 × 54.00 mm      •      4 層      •      電源端子側が上      •      取付穴 4 × Ø2.50 mm',27,sub)
 box(24.75,27,49.5,54,mask,.15)
 for y in (20.5,30.5,40.5):
  for x in range(1,49):box(x,y,.52,.045,'#449489')
 for n,x,y,X,Y,w,l in a['lines']:
  if l!=0:continue
  c='#61b8a1' if n=='GND' else '#faab72' if n.startswith('V') else '#80ddfa' if n.startswith(('NIM','DRV')) else '#ffdf79'
  if x==X and y==Y:
   box(x,y,w,w,c,w/2);box(x,y,.28,.28,'#173744',.14)
  else:d.line([pt(x,y),pt(X,Y)],fill=c,width=max(3,int(w*scale)))
 for n,(x,y,deg,bb,pads) in a['parts'].items():
  for px,py,w,h,rot,dr,net in pads:
   if rot%180:w,h=h,w
   box(px,py,w,h,gold if net!='GND' else '#ddce99',min(w,h)*(.5 if dr or n.startswith('TP') else .16))
   if dr:box(px,py,dr,dr,bg if n[0]=='H' else '#183847',dr/2)
  if n.startswith('TP'):t(x,y,n[2:],15,ink);continue
  if copper or n[0]=='H':continue
  if n=='J9':
   box(x,2.15,8.94,6.8,'#b6c9d4',.4,ink);box(x,-.95,8.6,.43,ink,.1);t(x,2.1,'USB-C',33,ink)
  elif n[0]=='J':
   sign=-1 if x<24 else 1
   box(x+sign*8.9,y,10.3,6.8,'#b1c5d1',.32,ink);box(x+sign*13.65,y,.7,6.9,'#819eac',.1,ink)
   box(x,y,7.05,7.0,'#ccd9e0',.6,ink)
   t(x,y-.62,('IN ' if sign<0 else 'OUT ')+str((int(n[1])-1)%4+1),30,ink);t(x,y+.85,n,20,sub)
  elif n[0]=='U':
   box(x,y,2.45,2.97,'#182633',.16,'#7291a4');t(x,y,n,21)
  else:
   w,h=(3,1.67) if n=='D1' else (1.13,.70) if n[0]=='D' else (1.78,.92)
   if deg%180:w,h=h,w
   box(x,y,w,h,'#af783b' if n[0]=='C' else '#172532',.07)
   t(x,y,n,11 if n[0]=='D' and n!='D1' else 15,'white',deg%180)
 for x,y,w,h in [(25.85,4.3,10.1,11.6),(37.5,2.5,11,4)]:
  box(x,y,w,h,'#fff1d7',.15,'#ea9357')
 t(25.85,3,'DC-044A',32,orange);t(25.85,5,'位置のみ',25,orange);t(37.5,1.8,'入力保護・切替',24,orange);t(37.5,3.2,'候補領域',20,orange)
 text(800,1653,'橙の枠は未実装・未配線　　｜　　黄丸の番号は TP1～9　　｜　　製造用データではありません',26,orange)
 text(800,1710,'信号の流れ　　左側 LEMO   →   比較器 TLV3601   →   アンプ OPA695   →   右側 LEMO',26,ink)
 im.save('copper.png' if copper else 'board.png')
 if not copper:im.resize((720,792)).save('board-small.png')
