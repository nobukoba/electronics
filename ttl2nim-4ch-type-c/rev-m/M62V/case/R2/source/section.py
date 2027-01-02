from PIL import Image,ImageDraw,ImageFont
import FreeCAD as F,Part
s=Part.read('fit.step').Solids
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1780,1280),'#f4f7fa');d=ImageDraw.Draw(im)
def label(x,y,t,h=28,c='#163249'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',h),fill=c,anchor='lm')
def p(x,z):return (520+(x+2.025)*51,1090-z*51)
label(65,65,'M62V R2    /    H2  取付穴の軸断面',48)
label(70,124,'背面側・左下    |    組立 STEP の断面    |    単位 mm',24)
for i,c in [(0,'#6b8ba4'),(1,'#385875'),(10,'#087562'),(2,'#ecae53'),(3,'#db744b')]:
 for w in s[i].slice(F.Vector(0,1,0),-3.75):
  if w.BoundBox.XMin>7:continue
  points=[p(t.x,t.z) for t in w.discretize(Deflection=.01)]
  d.polygon(points,fill=c,outline='#1a3446',width=2)
d.rectangle((950,125,1779,1180),fill='#f4f7fa')
import pathlib
L=int(pathlib.Path.cwd().name)
z0,dep,hd,tip,nz=(-1.5,4.65,0.55,1.30,1.95) if L==18 else (0,4.55,1.05,1.20,3.35)
for z in [z0,5.5,7.1,18]:
 x,y=p(-2.025,z);d.line((100,y,877,y),fill='#9bb0bf',width=2);label(23,y,str(z),22)
for y0 in range(155,1180,26):d.line((520,y0,520,y0+13),fill='#456079',width=2)
for z,t,t2 in [(16.45,f'M3 × {L}   十字穴付き皿ねじ',f'頭径 6.00   /   天面から {hd:.2f} 引っ込み'),(12.1,'上ケース支柱','通し穴 Ø3.50   /   座面外径 6.76'),(6.3,'基板  1.60','NPTH  Ø3.40   /   スペーサーは積層時のみ'),(nz,'六角ナット   対辺 5.50',f'回り止め穴の対辺 5.85   /   深さ {dep:.2f}'),(z0+.95,'ねじ先端',f'底面から 0.95 引っ込み   /   ナットから {tip:.2f} 通過')]:
 x,y=p(-2.025,z);d.line((635,y,971,y),fill='#93a9b9',width=3);label(995,y-18,t,35);label(995,y+31,t2,24,'#456079')
label(65,1232,'公称寸法。ねじ山・先端面取り・造形誤差は図示省略。',24)
im.save('section.png');im.thumbnail((690,490));im.save('section-small.png')
