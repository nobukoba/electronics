"""Rev Y SMA-only, board cross-section electrostatics. mm throughout."""
from pathlib import Path
import numpy as np
import re,zipfile,csv
here=Path(__file__).resolve().parent
# Slice through the interior of the SMA pads, in Gerber coordinates.
xc,yc=2.20,13.10
def section(ext,folder="SMA-only"):
    with zipfile.ZipFile(here.parent/f'jlcpcba/{folder}/{folder}-Gerber.zip') as z:
        rows=z.read(next(k for k in z.namelist() if k.endswith(ext))).decode().splitlines()
    result=[];region=False;tools={};net=''
    def add(a,b):
        if b>yc-6 and a<yc+6:result.append((net,max(-6,a-yc),min(6,b-yc)))
    for line in rows:
        if line.startswith('%TO.N,'):net=line[6:-2]
        if line.startswith('%ADD'):
            idx,kind,size=re.match(r'%ADD(\d+)([RC]),(.*)\*%',line).groups()
            tools['D'+idx+'*']=kind,list(map(float,size.split('X')))
        if line in tools:kind,dim=tools[line]
        if line=='G36*':region=True;cuts=[]
        if line=='G37*':
            assert len(cuts)%2==0
            edges=sorted(cuts)
            for a,b in zip(edges[::2],edges[1::2]):add(a,b)
            region=False
        if not line.startswith('X'):continue
        x,y,op=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D(\d+)\*',line).groups())
        x/=1e6;y/=1e6
        if op==1 and region:
            if (u<=xc<x) or (x<=xc<u):cuts.append(v+(xc-u)*(y-v)/(x-u))
        elif op==1:
            # No track strokes intersect this particular cut.
            assert max(u,x)+dim[0]/2<xc or min(u,x)-dim[0]/2>xc or min(v,y)>yc+7 or max(v,y)<yc-7
        elif op==3 and abs(x-xc)<dim[0]/2:
            r=dim[-1]/2 if kind=='R' else ((dim[0]/2)**2-(xc-x)**2)**.5
            add(y-r,y+r)
        u,v=x,y
    return result
def grid(anchors,h):
    a=sorted(set(round(x,6) for x in anchors))
    out=[]
    for l,r in zip(a,a[1:]):
        step=max(h,.06)*(1 if abs((r+l)/2)<3 else 2)
        out.extend(np.linspace(l,r,max(1,int(np.ceil((r-l)/step))),endpoint=False))
    # Geometric refinement around metal edges
    edges=[-.6,.6,-.830499,.830499] if 0.6 in a else [-.65,.65,-.880499,.880499] if .65 in a else [s for s in a if -.04<=s<=1.75 and s not in (-1,)]
    pts=list(out)+[a[-1]]
    if h<=.04:
        for s in edges:
            for sign in (-1,1):
                for delta in h*1.6**np.arange(15):
                    if delta>.36:break
                    point=s+delta*sign
                    if min(abs(q-point) for q in pts)>delta*.26:pts.append(point)
    return np.sort(pts)
def solve(layers,er,h,thickness=1.53,extent=8,cu=.035):
    # Default copper is 35 um; 1.60 overall nominal. Air above and below, no mask.
    x=grid([-extent,-6,-3,0,3,6,extent]+[p for layer in layers for n,a,b in layer for p in [a,b]],h)
    y=grid([-extent,-3,-1,-cu,0,thickness,thickness+cu,thickness+1,3,extent],h)
    fixed=np.zeros((len(y),len(x)),bool)
    val=np.zeros_like(fixed,float)
    for layer,base in zip(layers,[-cu,thickness]):
        for n,a,b in layer:
            m=(x[None,:]>=a-1e-6)&(x[None,:]<=b+1e-6)&(y[:,None]>=base-1e-6)&(y[:,None]<=base+cu+1e-6)
            fixed[m]=True
            if n=='OUT':val[m]=1
    # Finite volumes with zero normal flux at outer boundary.
    dx=np.diff(x);dy=np.diff(y)
    e=np.where((y[:-1]>=0)&(y[1:]<=thickness+1e-8),er,1.)
    def avg(w):return (np.r_[0,w]+np.r_[w,0])/2
    gx=avg(e*dy)[:,None]/dx
    gy=(e/dy)[:,None]*avg(dx)
    diag=np.pad(gx,((0,0),(1,0)))+np.pad(gx,((0,0),(0,1)))+np.pad(gy,((1,0),(0,0)))+np.pad(gy,((0,1),(0,0)))
    def apply(z):
        w=diag*z
        w[:,1:]-=gx*z[:,:-1];w[:,:-1]-=gx*z[:,1:]
        w[1:]-=gy*z[:-1];w[:-1]-=gy*z[1:]
        w[fixed]=0
        return w
    r=-apply(val);p=r/diag;rr=(p*r).sum()
    for i in range(4000):
        q=apply(p);alpha=rr/(q*p).sum()
        val+=alpha*p;r-=alpha*q
        w=r/diag;rn=(w*r).sum()
        if rn<1e-15:break
        p=w+(rn/rr)*p;rr=rn
    else:raise RuntimeError('convergence')
    assert val.min()>-1e-5 and val.max()<1.00001
    cap=8.8541878128e-12*((gx*np.diff(val,axis=1)**2).sum()+(gy*np.diff(val,axis=0)**2).sum())
    return cap,x,y,val
if __name__=='__main__':
    layers=[section(k) for k in ('gbl','gtl')]
    print(layers,flush=True)
    assert all(n in ('SHIELD','OUT') for layer in layers for n,a,b in layer)
    assert any(n=='OUT' and abs(b-a-1.2)<1e-6 for n,a,b in layers[1])
    with (here/'field.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('mesh_parameter_mm boundary_mm core_mm er C_pF_mm L_nH_mm Z_ohm delay_ps_mm'.split())
        for h,d,t,ers in [(.16,8,1.53,[4.3]),(.08,8,1.53,[4.3]),(.04,8,1.53,[4.3]),(.02,8,1.53,[4.3]),(.01,8,1.53,[4.3]),(.005,8,1.53,[4.0,4.3,4.6]),(.08,12,1.53,[4.3]),(.08,8,1.43,[4.3]),(.08,8,1.63,[4.3])]:
            c0=solve(layers,1,h,t,d)[0]
            L=1/(299792458**2*c0)
            for er in ers:
                c,x,y,v=solve(layers,er,h,t,d)
                row=[h,d,t,er,c*1e9,L*1e6,(L/c)**.5,(L*c)**.5*1e9]
                print(row,flush=True);w.writerow(np.round(row,7));f.flush()

