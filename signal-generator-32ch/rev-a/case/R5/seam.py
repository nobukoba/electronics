"""Assembled and separated R5 shells, rendered from released meshes."""
import outline as o
from PIL import Image,ImageDraw
o.page=Image.new('RGB',(1600*o.S,1130*o.S),'#f1f5f8')
o.d=ImageDraw.Draw(o.page)
t=o.text
t(48,54,'SG32   /   R5     上下ケースの合わせ目',35,o.ink,True)
pal={'lid':[108,186,241],'base':[249,156,63]}
for x,k,title in [(950,'lid','上ケース'),(1190,'base','下ケース')]:
 o.d.rectangle((x*2,76,(x+30)*2,136),fill=tuple(pal[k]))
 t(x+42,54,title,22,o.ink,True)
o.line(48,104,1552,104)
allitems=o.items
for i in range(2):
 x=42+772*i
 t(x+370,153,['組立時','上ケースを 4 mm 持ち上げた状態'][i],27,o.teal,True,'mm')
 for j in range(2):
  o.items=[]
  for a,c,k in allitems:
   if i and k=='part' and a[:,:,2].min()>29:continue
   a=a+[24.5*j,0,2.5*j-2*i+4*i*(k=='lid')]
   o.items.append((a,pal.get(k,c),k))
  if not j:o.render(x,192,740,280,7.45,[0,-1,0],[0,0,1])
  else:o.render(x,535,740,440,15.6,[0,1,0],[0,0,1])
 t(x+370,495,'正面   /   KEL 68 極',22,o.ink,True,'mm')
 t(x+370,1004,'背面拡大   /   USB-C                    DC 5 V',22,o.ink,True,'mm')
o.line(48,1042,1552,1042)
t(48,1080,'上下の境界は底から 7.70 mm。緑は基板端。USB-C 下はプラグの根元が入るため、基板端の一部が見える。端子は概略形状。',20,o.ink)
o.page.resize((1600,1130),Image.Resampling.LANCZOS).save(o.out/'SG32-R5-seam.png')
