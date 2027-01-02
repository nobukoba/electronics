from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
from itertools import product
out=Path(__file__).resolve().parent
items=[]
for name,dz in [('base',0),('lid',6)]:
 a=np.fromfile(out/f'SG32-Q13-{name}.stl',offset=84,dtype=[('n','3f'),('v','(3,3)f'),('attr','u2')])['v'].astype(float)
 a[:,:,2]+=dz
 print(name,a.min((0,1)),a.max((0,1)))
 items.append((a,[251,251,248],name))
def box(x,y,z,w,h,d,col):
 v=np.array(list(product([-1,1],repeat=3)))*[w/2,h/2,d/2]+[x,y,z]
 tri=[]
 for i in range(3):
  for j in [-1,1]:
   q=v[(v[:,i]-[x,y,z][i])*j>0]
   tri.extend(q[[[0,1,2],[1,2,3]]])
 items.append((np.array(tri),col,'part'))
def disc(x,y,z,r,c,ax=1):
 a=np.linspace(0,np.pi*2,37);p=np.zeros((37,3));p[:,0]=np.cos(a)*r;p[:,ax]=np.sin(a)*r;p+=[x,y,z]
 items.append((np.array([[[x,y,z],u,v] for u,v in zip(p,p[1:])]),c,'part'))
dark=[37,48,58];black=[13,22,30];silver=[181,192,198];gold=[242,188,88]
box(47.5,38.5,7.7,90,72,1.6,[19,101,87])
box(47.5,5.1,12,58.31,17.4,7,dark)
box(47.5,-3.62,12,50,0.05,5.6,[93,105,116])
box(47.5,-3.66,12,47,.04,4.65,black)
for x in [20.8,74.2]:
 box(x,-3.64,12,2.4,.15,4.2,silver)
 box(x,-3.73,12,1.45,.05,2.9,black)
for x in np.arange(34)*1.27+47.5-33*1.27/2:
 for z in (11,13):box(x,-3.71,z,.41,.07,.58,gold)
box(15,70.3,14,9,14.4,11,dark)
for i,(r,c) in enumerate([(3.65,silver),(3.25,black),(1,gold)]):disc(15,77.52+i*.02,14.8,r,c,2)
box(32,74.5,10.25,9,9,3.5,silver)
box(32,79.03,10.25,8,.05,2.6,black)
box(32,79.08,10.25,6.2,.05,.6,[136,152,164])
S=2
W,H=1600,1130;bg=(227,235,241);ink='#112f44';teal='#00695f';mut='#455e70'
page=Image.new('RGB',(S*W,S*H),bg)
d=ImageDraw.Draw(page)
def text(x,y,t,size=22,c=ink,b=False,an='lm'):
 f=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',size*S)
 d.text((x*S,y*S),t,fill=c,font=f,anchor=an)
def line(x,y,u,v,c=mut,t=1.3):
 d.line((x*S,y*S,u*S,v*S),fill=c,width=round(t*S))
def render(x,y,w,h,scale,look,up):
 v=np.array(look,dtype=float);v/=np.linalg.norm(v)
 r=np.cross(up,v);r/=np.linalg.norm(r)
 tr=np.stack((r,np.cross(r,v),v)).T
 D=np.full((h*S,w*S),-1e4,np.float32);C=np.zeros((*D.shape,3),np.uint8)
 for a,color,name in items:
  b=(a-[47.5,38.5,15])@tr*scale*S+[w*S/2,h*S/2,0]
  normals=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1)[:,None])
  for tri,n,orig in zip(b,normals,a):
   (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=tri
   den=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
   if abs(den)<.001:continue
   l=max(0,int(min(x0,x1,x2)));rr=min(w*S,int(max(x0,x1,x2))+1);t=max(0,int(min(y0,y1,y2)));bt=min(h*S,int(max(y0,y1,y2))+1)
   if t>=bt or l>=rr:continue
   if n@v<0:n=-n
   light=.87+.114*n[2]-.133*n[0]-.038*n[1]
   if name=='part':light=min(1,light+.12)
   col=np.clip(np.array(color)*light+[0,2,5],0,255)
   for j in range(t,bt,180):
    sl=np.s_[j:min(j+180,bt),l:rr]
    yy,xx=np.ogrid[sl];xx=xx-x0;yy=yy-y0
    k=(xx*(y2-y0)-yy*(x2-x0))/den;m=(yy*(x1-x0)-xx*(y1-y0))/den
    z=z0+k*(z1-z0)+m*(z2-z0)
    mask=(k>=-1e-6)&(m>=-1e-6)&(k+m<=1.000001)&(z>D[sl])
    D[sl][mask]=z[mask];C[sl][mask]=col
    if name=='lid':
     zz=orig[0,2]+k*(orig[1,2]-orig[0,2])+m*(orig[2,2]-orig[0,2])
     C[sl][mask&(zz<6.24)]=[110,130,141]
 mask=D>-9999
 shade=np.zeros_like(D)
 for step in (3,11,25):
  for ax in [0,1]:
   for sign in [-1,1]:
    sd=np.roll(D,sign*step,axis=ax)-D
    shade+=np.clip((sd/step-2.1)*.045,0,.115)
 C=(C*np.maximum(.42,1-shade[:,:,None])).astype('uint8')
 alpha=Image.fromarray(mask.astype('uint8')*255)
 page.paste((117,139,151),((x+3)*S,(y+6)*S,(x+3+w)*S,(y+6+h)*S),alpha.filter(ImageFilter.GaussianBlur(6*S)))
 page.paste(Image.fromarray(C),(x*S,y*S),alpha)
def dim(x,y,u,v,s):
 line(x,y,u,v)
 for xx,yy in [(x,y),(u,v)]:line(xx-4,yy+6,xx+4,yy-6)
 if y==v:text((x+u)/2,y-19,s,22,teal,True,'mm')
 else:text(x+12,(y+v)/2,s,22,teal,True)
text(58,55,'SG32   /   32ch LVDS 信号発生器',35,ink,True)
text(1540,55,'ケース外形図     |     Q13     •     単位 mm',22,mut,True,'rm')
line(58,96,1540,96)
text(58,144,'01    組み立て時',24,teal,True)
text(58,194,'95 × 77 × 30 mm',34,ink,True)
render(35,228,868,483,6.08,[.55,-1,.57],[0,0,1])
text(869,686,'9600 白レジン',19,mut,False,'rm')
text(969,144,'02    上面',24,teal,True)
render(948,195,555,470,5.1,[0,0,1],[0,1,0])
dim(983,209,1468,209,'95')
dim(1490,234,1490,626,'77')
text(1225,680,'排気スリット  6 × 3.2  /  16本',21,mut,False,'mm')
line(58,722,1540,722)
text(58,766,'03    正面   /   KEL 68極',24,teal,True)
text(854,766,'04    背面   /   USB-C・DC入力',24,teal,True)
render(38,795,704,235,6.65,[0,-1,0],[0,0,1])
render(837,795,704,235,6.65,[0,1,0],[0,0,1])
dim(730,813,730,1012,'30')
text(391,1041,'前面開口  70 × 15.5   /   KELの突出  約3.6',19,mut,False,'mm')
text(1190,1041,'左  USB-C      右  DC 5 V・φ5.5 × 2.1（センター＋）',19,mut,False,'mm')
line(58,1071,1540,1071)
text(58,1100,'ケース本体は入稿STLから作図。基板と端子は位置確認用の概略形状。ねじ・ナット・脚・ケーブルは省略。',17,mut)
page.save(out/'SG32-Q13-outline.pdf','PDF',resolution=280,quality=95)
page.resize((W,H),Image.Resampling.LANCZOS).save(out/'SG32-Q13-outline.png')
