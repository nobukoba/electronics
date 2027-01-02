"""Assembled and separated R6 shells, rendered from released meshes."""
import outline as o
from PIL import Image,ImageDraw
o.page=Image.new('RGB',(1600*o.S,1130*o.S),'#f1f5f8')
o.d=ImageDraw.Draw(o.page)
t=o.text
t(48,54,'SG32   /   R6     上下ケースの合わせ目',35,o.ink,True)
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
t(48,1080,'緑は基板端。USB-C 下はプラグ用の逃げ。赤い印は干渉時に調整する樹脂の縁の例。接触した場所だけを削る。',21,o.ink)
# Witness marks on the assembled views. Use the same orthographic projection as render().
def mark(x,y,u,v):
 o.line(x,y,u,v,'#cb2f39',3.2)
def front(x,z):return 412+(x-47.5)*7.45,332+(15-z)*7.45
def rear(x,z):return 412+(23-x)*15.6,755+(12.5-z)*15.6
for fn,x,z,h in [(front,18.045,12,1.9),(front,76.955,12,1.9),(rear,10.2,14,2.3),(rear,19.8,14,2.3),(rear,27.23,10.6,.8),(rear,36.77,10.6,.8)]:
 mark(*fn(x,z-h),*fn(x,z+h))
for fn,x,z,w in [(front,47.5,8.2,6),(front,47.5,15.8,6),(rear,15,8.2,2.4),(rear,15,19.8,2.4),(rear,32,12.11,2.4),(rear,32,6.75,4)]:
 mark(*fn(x-w,z),*fn(x+w,z))
o.page.resize((1600,1130),Image.Resampling.LANCZOS).save(o.out/'SG32-R6-seam.png')
