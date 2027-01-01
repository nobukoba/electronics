"""Check straight sight lines through the external seam in the binary STL pair."""
from pathlib import Path
import numpy as np
from zipfile import ZipFile

archive=Path(__file__).resolve().parents[1]/'timing/Y4/gnd/bottom-only/case/slim/Y4G-SMA-slim-STL.zip'
def mesh(data):
    return np.frombuffer(data,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')],offset=84)['v'].astype(float)

def hit(t,o,d):
    # Moller-Trumbore, all origins in this batch share a direction.
    a,e,f=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]
    h=np.cross(d,f)
    det=(e*h).sum(1)
    k=np.abs(det)>1e-10
    r=o[:,None,:]-a[k]
    q=np.cross(r,e[k])
    u=(r*h[k]).sum(2)/det[k]
    v=(q*d).sum(2)/det[k]
    s=(q*f[k]).sum(2)/det[k]
    return ((u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(s>=0)&(s<1.5)).any(1)

with ZipFile(archive) as z:
    t=np.vstack([mesh(z.read(n+'-sma.stl')) for n in ('base','lid')])
L,W=34.35,28.70
assert np.allclose(t.min((0,1)),0) and np.allclose(t.max((0,1)),[L,W,11.85])
total=0
def check(x,y,nx,ny):
    global total
    pts=np.array([[a,b,z] for a,b in zip(x,y) for z in np.linspace(2.931,3.509,6)])
    # Select triangles in the local wall within reach of these rays.
    lo,hi=pts.min(0),pts.max(0)
    pad=np.array([1.51,1.51,.92])
    local=t[((t.min(1)<=hi+pad)&(t.max(1)>=lo-pad)).all(1)]
    for slope in np.linspace(-.60,.60,13):
        ok=hit(local,pts,np.array([nx,ny,slope]))
        assert ok.all(),(pts[~ok][:3],nx,ny,slope)
        total+=len(pts)
for side in [0,1]:
    x=np.arange(1.7,L-1.7,.10)
    y=np.arange(1.7,W-1.7,.10)
    if not side:
        x=x[abs(x-13)>3.851]
        y=y[abs(y-14.7)>3.681]
    check(x,x*0+side*W,0,1-2*side)
    check(y*0+side*L,y,1-2*side,0)
for sx in [-1,1]:
    for sy in [-1,1]:
        for angle in np.deg2rad(np.arange(5,90,5)):
            nx,ny=sx*np.cos(angle),sy*np.sin(angle)
            check([L/2-sx*(L/2-1.7)-nx*1.7],[W/2-sy*(W/2-1.7)-ny*1.7],nx,ny)
print('Seam sight lines blocked:',total)
