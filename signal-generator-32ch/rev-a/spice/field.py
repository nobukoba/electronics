"""Approximate odd-mode cross sections by finite-volume electrostatics, dimensions um."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from functools import lru_cache
@lru_cache(None)
def section(inner,w,gap,step=8):
    # Half of symmetric pair, V=0 on symmetry plane and conductors except trace at 1V.
    h,th,top=(108.8,15.2,550) if inner else (99.4,35,800)
    a=gap/2;b=a+w
    def grid(v):return np.concatenate([np.linspace(i,j,max(2,int(np.ceil((j-i)/step))),endpoint=False) for i,j in zip(v,v[1:])]+[[v[-1]]])
    x=grid([0,a,b,b+800]);y=grid([0,h,h+th,h+th+top])
    X,Y=np.meshgrid(x,y)
    hot=((Y>=h)&(Y<=h+th)&(X>=a)&(X<=b)).ravel()
    fixed=hot|((X==0)|(Y==0)|(Y==y[-1])|(X==x[-1])).ravel()
    nodes=np.arange(X.size).reshape(X.shape)
    nx=nodes[:-1,:-1].flatten()
    dx=np.diff(x)[None,:];dy=np.diff(y)[:,None]
    def cap(er):
        eps=er if inner else np.where(y[1:,None]<=h,er,1.)
        hor=(dy/dx*eps*.5).flatten();vert=(dx/dy*eps*.5).flatten()
        l=len(x)
        i=np.concatenate([nx,nx+l,nx,nx+1]);j=np.concatenate([nx+1,nx+l+1,nx+l,nx+l+1])
        v=np.concatenate([hor,hor,vert,vert])
        m=coo_matrix((np.r_[v,v,-v,-v],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(X.size,X.size)).tocsr()
        z=hot.astype(float);free=~fixed
        z[free]=spsolve(m[free][:,free],-(m@z)[free])
        return z@(m@z)*8.8541878128e-12
    c0=cap(1);c=cap(4.2)
    return 2/(299792458*np.sqrt(c*c0)),np.sqrt(c/c0)/.299792458
if __name__=='__main__':
    for inner in [False,True]:
        for w in [140,150,160,170,180]:
            print(inner,w,section(inner,w,320-w))
