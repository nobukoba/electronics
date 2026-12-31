"""Local electrostatic finite volumes for Rev Y Gerber only, lengths in mm."""
from pathlib import Path
from zipfile import ZipFile
import re,csv
from PIL import Image, ImageDraw
import numpy as np
base=Path(__file__).resolve().parent
def copper(ext,h,n,labels=None,center=(12.5,12.5),width_scale=1.):
    with ZipFile(base.parent/'gerber/PP417-Y-single-DRAFT.zip') as z:
        s=z.read(next(q for q in z.namelist() if q.endswith(ext))).decode()
    assert '%LPC' not in s and '%FSLAX46Y46' in s
    img=Image.new('L',(n,n))
    d=ImageDraw.Draw(img)
    aps={}; poly=None;net=''
    for l in s.splitlines():
        if l.startswith('%TO.N,'):net=l[6:-2]
        if l.startswith('%ADD'):
            k,t,a=re.match(r'%ADD(\d+)([CR]),(.*)\*%',l).groups()
            aps['D'+k+'*']=t,[v/h for v in map(float,a.split('X'))]
        if l in aps:t,dim=aps[l]
        col=(labels or {'PIN':2,'DRV':3}).get(net,1)
        if l=='G36*':poly=[]
        if l=='G37*':d.polygon(poly,fill=col);poly=None
        if not l.startswith('X'):continue
        a,b,op=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D(\d+)\*',l).groups())
        x,y=[(v/1e6-c)/h+n//2 for v,c in zip((a,b),center)]
        if poly is not None:poly.append((round(x),round(y)))
        elif op!=2:
            w,r=dim[0]/2,dim[-1]/2
            if op==1:
                assert t=='C'
                w*=width_scale;r*=width_scale
                d.line((round(u),round(v),round(x),round(y)),fill=col,width=max(1,round(2*w)))
                d.ellipse((round(u-w),round(v-r),round(u+w),round(v+r)),fill=col)
            (d.ellipse if t=='C' else d.rectangle)((round(x-w),round(y-r),round(x+w),round(y+r)),fill=col)
        u,v=x,y
    return np.asarray(img)
def solve(h,side,net,er=4.3):
    n=2*round(side/2/h)+1
    a,b=[copper(k,h,n) for k in ('gbl','gtl')]
    assert all(np.sum(a==i)>1 and not np.any(b==i) for i in ([2,3] if net==4 else [net]))
    air=np.array([.035,.10,.21,.4,.72,1.2,2,3.4])
    z=np.r_[-air[::-1],0,.07,.17,.32,.52,.765,1.01,1.21,1.36,1.46,1.53,1.53+air]
    dz=np.diff(z); e=np.where((z[:-1]>=0)&(z[1:]<=1.53),er,1)
    g=((np.r_[0,e*dz]+np.r_[e*dz,0])/2)[:,None,None]
    k=(e*h*h/dz)[:,None,None]
    diag=4*g+np.pad(k,((1,0),(0,0),(0,0)))+np.pad(k,((0,1),(0,0),(0,0)))
    v=np.zeros((len(z),n,n)); fixed=np.zeros_like(v,bool)
    for i,m in [(7,a),(8,a),(-9,b),(-8,b)]:
        fixed[i]=m>0;v[i]=(m>=2) if net==4 else m==net
    fixed[:,[0,-1]]=True;fixed[:,:,[0,-1]]=True
    def apply(u):
        q=u*diag
        q[1:]-=k*u[:-1];q[:-1]-=k*u[1:]
        q[:,1:]-=g*u[:,:-1];q[:,:-1]-=g*u[:,1:]
        q[:,:,1:]-=g*u[:,:,:-1];q[:,:,:-1]-=g*u[:,:,1:]
        q[fixed]=0
        return q
    r=-apply(v);p=r/diag;rr=(p*r).sum()
    for it in range(1500):
        q=apply(p);alpha=rr/(p*q).sum()
        v+=alpha*p;r-=alpha*q
        w=r/diag;rn=(w*r).sum()
        if rn<1e-10:break
        p=w+(rn/rr)*p;rr=rn
    else:raise RuntimeError('convergence')
    energy=(k*np.diff(v,axis=0)**2).sum()+sum((g*np.diff(v,axis=j)**2).sum() for j in (1,2))
    assert v.min()>-1e-4 and v.max()<1.0001
    if h==.1 and net!=4:
        np.savez(base/f'field{net}.npz',v=v[8],mask=a,h=h)
    return [h,side,er,{2:'PIN',3:'DRV',4:'BOTH'}[net],it+1,energy*.0088541878128]
if __name__=='__main__':
    with (base/'cap.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('step_mm side_mm er node iterations pF'.split())
        for h,side in [(.15,12),(.1,12),(.1,15),(.075,12)]:
            for node in [2,3,4]:
                row=solve(h,side,node)
                w.writerow(row);f.flush();print(row,flush=True)
