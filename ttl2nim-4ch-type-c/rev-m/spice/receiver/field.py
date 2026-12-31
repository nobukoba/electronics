"""2-D finite volume electrostatic extraction. Coordinates in mm."""
import numpy as np, re, csv
from pathlib import Path
def field(w,h,er,n=1,gap=None):
 # Graded mesh. Outer walls and reference plane grounded.
 def axis(a,b,m):return np.linspace(a,b,n*m+1)
 p=0 if gap is None else w+gap
 edge=p+w/2
 far=np.geomspace(.01/n,4,28*n)
 x=np.r_[-w/2-far[::-1],axis(-w/2,w/2,20),edge+far]
 if p:x=np.unique(np.r_[x,axis(w/2,p-w/2,26)[1:-1],axis(p-w/2,edge,20)])
 y=np.r_[axis(-h,0,14),axis(0,.035,5)[1:],.035+far]
 X,Y=np.meshgrid(x,y)
 metal=(Y>=0)&(Y<=.035)
 hot=metal&(abs(X)<=w/2+1e-9)
 cold=metal&(abs(X-p)<=w/2+1e-9) if p else np.zeros_like(hot)
 dx,dy=np.diff(x),np.diff(y)
 eps=np.where(y[:-1]<0,er,1.)
 # conductance of each horizontal and vertical flux link
 gx=(dy*eps)[:,None]/dx/2
 gx=np.pad(gx,((0,1),(0,0)))+np.pad(gx,((1,0),(0,0)))
 gy=(eps/dy)[:,None]*dx/2
 gy=np.pad(gy,((0,0),(0,1)))+np.pad(gy,((0,0),(1,0)))
 a,b,c,d=gx[1:-1,:-1],gx[1:-1,1:],gy[:-1,1:-1],gy[1:,1:-1]
 den=a+b+c+d
 u=hot.astype(float)
 free=~(hot|cold)[1:-1,1:-1]
 idx=np.indices(free.shape).sum(0)%2
 masks=[(free&(idx==k))*(1.84 if n==1 else 1.96) for k in [0,1]]
 v=u[1:-1,1:-1]
 for i in range(25000):
  for mask in masks:
   du=(a*u[1:-1,:-2]+b*u[1:-1,2:]+c*u[:-2,1:-1]+d*u[2:,1:-1])/den-v
   v+=mask*du
  if i%20==0 and np.max(abs(du)*free)<1e-7:break
 else:raise RuntimeError('residual')
 def q(mask):
  m=mask.astype(float)
  return 8.8541878128*(np.sum(gx*np.diff(u,axis=1)*np.diff(m,axis=1))+np.sum(gy*np.diff(u,axis=0)*np.diff(m,axis=0)))
 return q(hot),-q(cold)
def solve(w,h,er,n=1,gap=None):
 ca=field(w,h,1,n,gap)[0]
 cp,cm=field(w,h,er,n,gap)
 z=1e12/(299792458*np.sqrt(ca*cp))
 return [w,h,er,n,gap,z,cp*.001,z*z*cp*1e-6,z*cp*.001,cm*.001]
