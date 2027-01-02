import numpy as np
from pathlib import Path
tri=np.fromfile(Path(__file__).with_name('SG32-R3-lid.stl'),offset=84,dtype=[('n','3f'),('v','(3,3)f'),('attr','u2')])['v'].astype(float)
def ray(axis,u,v,lo,hi):
 a,b,c=tri[:,:,[(axis+1)%3,(axis+2)%3,axis]].transpose(1,0,2)
 b=b-a;c=c-a
 d=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 d[abs(d)<1e-12]=np.nan
 h=((u-a[:,0])*c[:,1]-(v-a[:,1])*c[:,0])/d
 k=((v-a[:,1])*b[:,0]-(u-a[:,0])*b[:,1])/d
 vals=(a[:,2]+h*b[:,2]+k*c[:,2])[(h>=0)&(k>=0)&(h+k<=1)]
 return sorted(x for x in vals if lo<x<hi)
for name,axis,u,v,lo,hi in [('N',0,8.53,29.75,47,55),('T',2,44.4,.25,20,26),('N floor',2,48.4,8.53,27,31),('T floor',1,24.9,44.4,-1,3),('top',2,31,8.53,27,31),('front',1,24.9,31,-1,3)]:
 a=ray(axis,u,v,lo,hi)
 print(name,np.round(a,4),np.round(np.diff(a)[::2],4))
