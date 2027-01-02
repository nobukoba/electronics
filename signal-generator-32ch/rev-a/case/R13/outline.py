from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
from itertools import product
out=Path(__file__).resolve().parent
items=[]
for name,dz in [('base',0),('lid',0)]:
 a=np.fromfile(out/f'SG32-R13-{name}.stl',offset=84,dtype=[('n','3f'),('v','(3,3)f'),('attr','u2')])['v'].astype(float)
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
box(40,27.5,7.7,75,50,1.6,[19,101,87])
box(40,6.925,12,58.31,13.75,7,dark)
box(40,-1.775,12,46.23,3.65,7,dark)
box(40,-3.62,12,45,.05,4.55,black)
for x in [13.33,66.67]:
 box(x,.03,12,3.8,.04,4.6,silver)
 box(x,0,12,2.1,.02,3.4,black)
for x in np.arange(34)*1.27+40-33*1.27/2:
 for z in (11,13):box(x,-3.71,z,.41,.07,.58,gold)
box(16.2,44.3,14,9,14.4,11,dark)
for i,(r,c) in enumerate([(3.65,silver),(3.25,black),(1,gold)]):disc(16.2,51.52+i*.02,15,r,c,2)
box(32.4,47.825,10.23,8.94,7.35,3.16,silver)
box(32.4,51.52,10.23,5.6,.02,2.60,black)
for x in [29.6,35.2]:disc(x,51.54,10.23,1.3,black,2)
box(32.4,51.56,10.23,6.2,.02,.6,[136,152,164])
for name,col in [('screws',[117,143,165]),('nuts',[207,155,84])]:
 a=np.fromfile(out/(name+'.stl'),offset=84,dtype=[('n','3f'),('v','(3,3)f'),('attr','u2')])['v'].astype(float)
 items.append((a,col,name))
S=2
W,H=1600,1130;bg=(227,235,241);ink='#112f44';teal='#00695f';mut='#455e70'
page=Image.new('RGB',(S*W,S*H),bg)
d=ImageDraw.Draw(page)
def text(x,y,t,size=22,c=ink,b=False,an='lm'):
 f=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',size*S)
 d.text((x*S,y*S),t,fill=c,font=f,anchor=an)
def line(x,y,u,v,c=mut,t=1.3):
 d.line((x*S,y*S,u*S,v*S),fill=c,width=round(t*S))
def render(x,y,w,h,scale,look,up,center=(40,27.5,15.75)):
 v=np.array(look,dtype=float);v/=np.linalg.norm(v)
 r=np.cross(up,v);r/=np.linalg.norm(r)
 tr=np.stack((r,np.cross(r,v),v)).T
 D=np.full((h*S,w*S),-1e4,np.float32);C=np.zeros((*D.shape,3),np.uint8)
 for a,color,name in items:
  b=(a-center)@tr*scale*S+[w*S/2,h*S/2,0]
  normals=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1)[:,None])
  for tri,n,orig in zip(b,normals,a):
   (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=tri
   den=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
   if abs(den)<.001:continue
   l=max(0,int(min(x0,x1,x2)));rr=min(w*S,int(max(x0,x1,x2))+1);t=max(0,int(min(y0,y1,y2)));bt=min(h*S,int(max(y0,y1,y2))+1)
   if t>=bt or l>=rr:continue
   if n@v<0:n=-n
   light=.85+.14*n[2]*np.sign(v[2])-.133*n[0]-.038*n[1]
   if name=='part':light=min(1,light+.12)
   col=np.clip(np.array(color)*light+[0,2,5],0,255)
   for j in range(t,bt,180):
    sl=np.s_[j:min(j+180,bt),l:rr]
    yy,xx=np.ogrid[sl];xx=xx-x0;yy=yy-y0
    k=(xx*(y2-y0)-yy*(x2-x0))/den;m=(yy*(x1-x0)-xx*(y1-y0))/den
    z=z0+k*(z1-z0)+m*(z2-z0)
    mask=(k>=-1e-6)&(m>=-1e-6)&(k+m<=1.000001)&(z>D[sl])
    D[sl][mask]=z[mask];C[sl][mask]=col
    if name=='screws' and n[2]>.99 and orig[0,2]<30.8 and orig[0,2]>30.5:C[sl][mask]=[40,52,62]
    if name=='lid':
     zz=orig[0,2]+k*(orig[1,2]-orig[0,2])+m*(orig[2,2]-orig[0,2])
     yy3=orig[0,1]+k*(orig[1,1]-orig[0,1])+m*(orig[2,1]-orig[0,1])
     C[sl][mask&(((abs(zz-30.5)<.001)&(n[2]>.99))|((abs(yy3-1.0)<.001)&(zz>20)&(n[1]<-.99)))]=[69,86,99]
     C[sl][mask&(zz<8.3)]=[110,130,141]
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
if __name__=='__main__':
 text(58,55,'SG32   /   32ch LVDS 信号発生器',35,ink,True)
 text(1540,55,'ケース外形図     |     R13     •     単位 mm',22,mut,True,'rm')
 line(58,96,1540,96)
 text(58,144,'01    正面側から',24,teal,True)
 text(58,194,'80 × 55 × 31.5 mm',34,ink,True)
 render(34,215,755,488,4.62,[.48,-1,1.4],[0,0,1])
 text(846,144,'02    背面側から',24,teal,True)
 text(846,194,'USB-C  /  DC 5 V',32,ink,True)
 render(802,215,755,488,6.02,[-.55,1,.57],[0,0,1])
 line(58,722,1540,722)
 text(58,766,'03    正面   /   KEL 68極',24,teal,True)
 text(854,766,'04    背面   /   USB-C・DC入力',24,teal,True)
 render(38,795,704,235,6.65,[0,-1,0],[0,0,1])
 render(837,795,704,235,6.65,[0,1,0],[0,0,1])
 dim(730,803,730,1012,'31.5')
 text(391,1041,'樹脂開口  58.91 × 7.60    /    KELの突出  約3.6',19,mut,False,'mm')
 text(1190,1041,'左  USB-C      右  DC 5 V・φ5.5 × 2.1（センター＋）',19,mut,False,'mm')
 line(58,1071,1540,1071)
 text(58,1100,'上下ケースのみで端子周囲を形成。端子は概略形状。凹彫りは濃色で強調。脚・ケーブルは省略。',17,mut)
 page.save(out/'SG32-R13-outline.pdf','PDF',resolution=280,quality=95)
 page.resize((W,H),Image.Resampling.LANCZOS).save(out/'SG32-R13-outline.png')
 allparts=items[:]
 for interior in (False,True):
  page=Image.new('RGB',(W*S,875*S),bg);d=ImageDraw.Draw(page)
  text(50,49,'SG32    /    R13     '+('内側の支柱と座面' if interior else '外側からの固定'),33,ink,True)
  text(1540,49,'80 × 55 × 31.5 mm',23,mut,True,'rm')
  line(50,95,1540,95)
  for i,part in enumerate(['lid','base']):
   x=35+765*i
   items=[p for p in allparts if p[2]==part or (not interior and p[2] in ('screws','nuts'))]
   text(x+30,144,(['蓋の内側','底ケースの内側'] if interior else ['天面   /   M2 × 30 皿ねじ','底面   /   M2 六角ナット'])[i],27,teal,True)
   z=20 if i==0 else 4.55
   look=([.20,.28,-1] if i==0 else [.2,-.28,1]) if interior else [0,0,1-2*i]
   render(x,188,755,575,7.50 if interior else 8.8,look,[0,1,0],(40,27.5,z))
   text(x+378,792,(['根元を広げた支柱   /   先端径 4.80 mm','六角穴の周囲を補強   /   貫通穴径 2.50 mm'] if interior else ['皿頭は天面から 0.50 mm 内側','ナットは 2.60 mm、ねじ先は 1.00 mm 内側'])[i],21,ink,True,'mm')
  text(50,842,'造形用データから描画。ねじとナットは識別用に色分け。寸法は公称値。',17,mut)
  page.resize((W,875),Image.Resampling.LANCZOS).save(out/('inside.png' if interior else 'outside.png'))
