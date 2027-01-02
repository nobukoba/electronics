"""STL elevations. Keep film and the two shells separate."""
import outline as o
from PIL import Image,ImageDraw
o.page=Image.new('RGB',(1600*o.S,1060*o.S),'#f1f5f8')
o.d=ImageDraw.Draw(o.page)
t=o.text
t(48,54,'SG32   /   R4     ケースの合わせ目',36,o.ink,True)
pal={'lid':[108,186,241],'base':[249,156,63],'film':[166,118,223]}
for x,k,title in [(782,'lid','上ケース'),(984,'base','下ケース'),(1185,'film','目隠しシート  0.10 mm')]:
 o.d.rectangle((x*2,76,(x+30)*2,136),fill=tuple(pal[k]))
 t(x+42,54,title,22,o.ink,True)
o.line(48,104,1552,104)
allitems=o.items
for i in range(2):
 x=42+772*i
 t(x+370,153,['貼る前','貼った後'][i],29,o.teal,True,'mm')
 for j in range(2):
  o.items=[]
  for a,c,k in allitems:
   if c==[216,223,224]:
    if i==0:continue
    c=pal['film']
   if j:a=a+[24.5,0,2.5]
   o.items.append((a,pal.get(k,c),k))
  if not j:o.render(x,200,740,244,7.45,[0,-1,0],[0,0,1])
  else:o.render(x,538,740,395,15.6,[0,1,0],[0,0,1])
 t(x+370,477,'正面   /   KEL 68 極',22,o.ink,True,'mm')
 t(x+370,960,'背面拡大   /   USB-C                    DC 5 V',22,o.ink,True,'mm')
o.line(48,994,1552,994)
t(48,1026,'青とオレンジの境界が上下の合わせ目（底から 7.60 mm）。紫は組立後に貼る別部品。色は説明用、端子は概略形状。',21,o.ink)
o.page.resize((1600,1060),Image.Resampling.LANCZOS).save(o.out/'SG32-R4-seam.png')
