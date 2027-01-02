import FreeCAD as F,Part,numpy as np,math
from PIL import Image,ImageDraw,ImageFont
V=F.Vector
s=Part.read('fit.step').Solids
def mesh(a):
 v,f=a.tessellate(.028)
 return np.array([list(p) for p in v])[np.array(f)]
def color(i):
 if i<2:return [[67,88,110],[55,76,99]][i]
 if i==10:return [30,127,103]
 if i==35:return [46,51,62]
 if i in [27,28]:return [50,51,63]
 if 20<=i<25:return [229,182,78]
 return [195,202,211]
parts=[]
def block(x,y,z,w,h,l):
 a=Part.makeBox(w,l,h,V(x-w/2,y,z-h/2))
 return a.makeFillet(.45,[e for e in a.Edges if abs(e.Length-l)<.01])
plugs=[]
for x,y,z,w,h,col in [(7.575,53.5,8.76,14.4,7.52,[25,147,148]),(21.875,53.8,10.6,12,11.6,[205,133,62])]:
 plugs.append((mesh(block(x,y,z,w,h,11)),col))
 plugs.append((mesh(Part.makeCylinder(2.1,9,V(x,y+11,z),V(0,1,0))),[47,61,71]))
plugs+=[(mesh(block(7.575,52.25,8.76,8.4,2.46,1.25)),[189,201,216]),(mesh(Part.makeCylinder(2.75,1.3,V(21.875,52.5,10.6),V(0,1,0))),[175,185,195])]
def view(front=False,connected=False):
 W,H=(2600,900) if front else (2180,1900)
 pix=np.full((H,W,3),[239,244,247],np.uint8);depth=np.full((H,W),-1e5)
 az,el=(math.pi,0) if front else (2.43,angle)
 u=np.array([math.cos(az),math.sin(az),0])
 w=np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])
 mat=np.stack([u,-np.cross(w,u),w]).T
 for p,col in parts+(plugs if connected else []):
  q=(p-[21.875,32 if connected else 23.1,9])@mat*(41 if front else 19.8)+[W/2,H/2,0]
  norm=-np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
  norm/=np.maximum(1e-10,np.linalg.norm(norm,axis=1)[:,None])
  light=.41+.65*np.maximum(0,norm@[.25,-.58,.77])+.31*np.maximum(0,norm@[-.88,-.18,.3])
  if col[0]>160:light+=.21*np.maximum(0,norm@[-.2,-.3,.93])**12
  colors=np.clip(light[:,None]*col,0,255).astype(np.uint8)
  lo=np.ceil(q.min(1)).astype(int);hi=np.floor(q.max(1)).astype(int)
  for j in np.where((norm[:,2]>1e-6)&(lo[:,0]<=hi[:,0])&(lo[:,1]<=hi[:,1]))[0]:
   l,t=lo[j,:2];r,b=hi[j,:2]
   if l<0 or r>=W or t<0 or b>=H:continue
   a,d,e=q[j];d=d-a;e=e-a
   xx=np.arange(l,r+1)-a[0];yy=np.arange(t,b+1)[:,None]-a[1]
   det=d[0]*e[1]-d[1]*e[0]
   u1=(xx*e[1]-yy*e[0])/det;v1=(yy*d[0]-xx*d[1])/det
   z=a[2]+u1*d[2]+v1*e[2];buf=depth[t:b+1,l:r+1]
   mask=(u1>=-1e-7)&(v1>=-1e-7)&(u1+v1<=1.0000001)&(z>buf)
   buf[mask]=z[mask];pix[t:b+1,l:r+1][mask]=colors[j]
 shade=np.ones((H,W),np.float32)
 for n in [2,5,12,22]:
  for ax in [0,1]:
   for sign in [-1,1]:shade-=.048*(np.roll(depth,n*sign,axis=ax)>depth+n*.9)
 shade[depth< -5000]=1
 return Image.fromarray((pix*shade[:,:,None]).astype('uint8')).resize((W//2,H//2),Image.Resampling.LANCZOS)
angle=1.1
parts=[(mesh(s[0]),color(0))]
view().save('inside-base.png')
angle=-1.1
parts=[(mesh(s[1]),color(1))]
view().save('inside-lid.png')