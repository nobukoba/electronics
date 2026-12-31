import numpy as np,csv
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def field(w,g,n,h=.21,er=4.4):
 def mesh(vals,nums):
  return np.unique(np.concatenate([a+(b-a)*(.5-.5*np.cos(np.linspace(0,np.pi,m*n+1)))[:-1] for a,b,m in zip(vals,vals[1:],nums)]+[[vals[-1]]]))
 x=mesh([-20,-5-w/2,-5+w/2,-g/2,g/2,5-w/2,5+w/2,20],[30,10,32,14,32,10,30])
 y=mesh([-h,0,.035,20],[10,4,50])
 X,Y=np.meshgrid(x,y)
 metal=(Y>=0)&(Y<=.035)
 hot=metal&(abs(X+5)<=w/2+1e-8)
 cold=metal&(abs(X-5)<=w/2+1e-8)
 fixed=hot|cold|(metal&(abs(X)<=g/2+1e-8))|(abs(X)==20)|(Y==-h)|(Y==20)
 dx,dy=np.diff(x),np.diff(y)
 eps=np.where(y[:-1]<0,er,1.)
 gx=(dy*eps)[:,None]/dx/2
 gx=np.pad(gx,((0,1),(0,0)))+np.pad(gx,((1,0),(0,0)))
 gy=(eps/dy)[:,None]*dx/2
 gy=np.pad(gy,((0,0),(0,1)))+np.pad(gy,((0,0),(1,0)))
 i=np.arange(X.size).reshape(X.shape)
 a,b,v=[np.r_[l.flatten(),r.flatten()] for l,r in [(i[:,:-1],i[:-1]),(i[:,1:],i[1:]),(gx,gy)]]
 M=coo_matrix((np.r_[v,v,-v,-v],(np.r_[a,b,a,b],np.r_[a,b,b,a]))).tocsr()
 u=hot.flatten().astype(float)
 f=~fixed.flatten()
 u[f]=spsolve(M[f][:,f],-(M@u)[f])
 q=(8.8541878*(M@u)).reshape(X.shape)
 return [q[hot].sum(),-q[cold].sum()]
with open('guard.csv','w',newline='') as h:
 wr=csv.writer(h,lineterminator='\n')
 wr.writerow('width_mm guard_mm mesh Cself_pF_m Cmutual_pF_m'.split())
 for w in [.28,.35,.42]:
  for g in [.65,1.6]:
   for n in ([1,2,3,4,5] if w==.35 else [1,2,3]):wr.writerow([w,g,n,*field(w,g,n)])

