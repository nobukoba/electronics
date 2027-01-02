import re,zipfile,numpy as np
from gerbonara import GerberFile
z=zipfile.ZipFile('SG32-ROUTE8B-QUOTE.zip')
s=z.read('sg32-PTH.drl').decode().replace('\r','')
assert 'T1C0.300\n' in s
p=np.array(re.findall(r'X([.\d]+)Y([.\d]+)',s.split('\nT1\n')[1].split('\nT')[0]),float)
assert len(np.unique(p,axis=0))==len(p)==491
for k in z.namelist():
 if not k.endswith(('gts','gbs','gtp')):continue
 obs=GerberFile.from_string(z.read(k).decode()).objects
 assert all(type(o).__name__=='Flash' for o in obs)
 # Round rectangle = inset box plus disk. Keep other macros boxed.
 def radius(o):
  a=type(o.aperture).__name__
  if a=='CircleAperture':return o.aperture.diameter/2
  if a=='ApertureMacroInstance' and 'RoundRect' in str(o.aperture):return max(getattr(v,'r',0) for v in o.to_primitives())
  return 0
 r=np.array([radius(o) for o in obs])
 b=np.array([o.bounding_box() for o in obs])
 b[:,0]+=r[:,None];b[:,1]-=r[:,None]
 d=np.linalg.norm(np.maximum(0,np.maximum(b[:,0]-p[:,None],p[:,None]-b[:,1])),axis=2)-r
 i,j=np.unravel_index(d.argmin(),d.shape)
 print(k,len(b),'nearest via',p[i],'hole to opening',round(d.min()-.15,5),'land to opening',round(d.min()-.255,5),'mm')
 assert d.min()>.255
for k in z.namelist():
 if k.endswith(('.gtl','.gbl','.g1','.g2','.g3','.g4')):
  (x,y),(u,v)=GerberFile.from_string(z.read(k).decode()).bounding_box()
  gap=min(x,y,75-u,50-v)
  print(k,'min edge gap',round(gap,5),'minus 0.2',round(gap-.2,5))
  assert gap>=.5
