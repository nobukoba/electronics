import shapely as sh,itertools,json
from shapely.affinity import translate
from shapely.geometry import LineString, box
# Monoline letters in mm. Square caps preserve nominal stroke width.
cap={
 'L':'04 00 20','V':'04 01 10 21 24','D':'00 04 14 23 21 10 00',
 'S':'24 04 02 22 20 00','F':'00 04 24|02 12','A':'00 04 24 20|02 22',
 'T':'04 24|14 10','N':'00 04 20 24','I':'00 04','M':'00 04 14 12|14 24 20',
 '1':'00 04','6':'24 04 00 20 22 02','C':'24 04 00 20','H':'00 04|02 22|24 20',
 'R':'00 04 24 22 02|02 20','P':'00 04 24 22 02','/':'00 24'}
lower={
 'g':'22 02 00 20|22 2-1 0-1','i':'00 02|03','t':'03 00 10|02 12',
 'h':'03 00|02 22 20','u':'02 00 20 22','b':'03 00 20 22 02','c':'22 02 00 20',
 'o':'00 02 22 20 00','m':'00 02 42 40|22 20','n':'00 02 22 20',
 'k':'00 03|22 01 20','a':'00 02 22 20 00|20 30','e':'20 00 02 22 21 01',
 'l':'03 00','r':'00 02 22','s':'22 02 01 21 20 00','.':'00','/':'00 23'}
def glyph(c,small,short=False):
 spec=(lower if small else cap)[c]
 sx=(1.9 if c in 'Mm' else 1.13) if not small else (1.85 if c=='m' else 1.03)
 sy=1.84 if small else 1.19
 paths=[]
 for part in spec.split('|'):
  pts=[(sx*int(u[0]),(5.51 if short and u[1:]=="3" and small and c!='/' else 4.45 if short and u[1:]=="3" and small else sy*int(u[1:]))) for u in part.split()]
  if len(pts)==1:
   x,y=pts[0];g=box(x-.45,y-.45,x+.45,y+.45)
  else:g=LineString(pts).buffer(.45,cap_style='square',join_style='mitre',mitre_limit=1.5)
  paths.append(g)
 return sh.union_all(paths).buffer(.07,join_style='mitre').buffer(-.07,join_style='mitre').simplify(.005)
def row(words,small,mid,y,spacing,space):
 a=[];x=0
 for c in words:
  if c==' ':x+=space;continue
  g=glyph(c,small,y>33)
  g=translate(g,x-g.bounds[0],y+.45)
  a.append(g);x=g.bounds[2]+spacing
 a=[translate(g,mid-(x-spacing)/2,0) for g in a]
 print(words,sh.union_all(a).bounds)
 return a
def make():
 a=row('LVDS / FAST NIM   16 CH',False,57.5,37.95,1.48,1.8)
 a+=row('RCNP',False,57.5,28.55,2.4,2)
 return [g for x in a for g in sh.get_parts(x)]
if __name__=='__main__':
 a=make()
 print('min gap',min(p.distance(q) for p,q in itertools.combinations(a,2)))
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(1040,240),'#1d4257');d=ImageDraw.Draw(im)
 for p in a:
  for r,color in [(p.exterior,'white')]+[(q,'#1d4257') for q in p.interiors]:
   d.polygon([(10*(x-5.5),10*(48-y)) for x,y in r.coords],fill=color)
 im.save('proof.png')
