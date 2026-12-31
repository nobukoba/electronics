"""Fit a passive local inductor. Never export the vendor data or coefficients."""
import numpy as np,os
from pathlib import Path
def model(nh=82):
    path=Path(os.environ['X_MODELS'])/f'LQW18AN{nh}NG00.s2p'
    assert '# Hz S RI R 50' in path.read_text(errors='ignore')
    raw=np.loadtxt(path,comments=['!','#'])
    raw=raw[raw[:,0]<=4e9]
    s=raw[:,1:].copy().view(complex).reshape(-1,2,2).transpose(0,2,1)
    w=2j*np.pi*raw[:,0]
    poles=2*np.pi*np.array([.07,.4,1.5,6])*1e9
    def residual(x):
        l,c,dc,rp,*rr=np.exp(x)
        z=dc+w*l*1e-9+np.sum(rr*w[:,None]/(w[:,None]+poles),axis=1)
        y=1/z+w*c*1e-12+1/rp
        trans=100*y/(1+100*y)
        delta=np.stack((1-trans,trans,trans,1-trans),1)-s.reshape(-1,4)
        return delta.copy().reshape(-1).view(float)
    x=np.log([80*nh/82,.032,.5,1e5,1,2,6,40])
    lam=.001
    for _ in range(150):
        r=residual(x)
        j=np.stack([(residual(x+v)-r)*1e5 for v in np.eye(len(x))*1e-5],1)
        step=np.linalg.solve(j.T@j+lam*np.eye(len(x)),-j.T@r)
        alt=x+np.clip(step,-.5,.5)
        if np.linalg.norm(residual(alt))<np.linalg.norm(r):x=alt;lam=max(lam*.4,1e-11)
        else:lam*=5
    error=abs(residual(x).view(complex)).max()
    print('coil S max error 50 MHz to 4 GHz',error,flush=True)
    assert error<.03
    l,c,dc,rp,*rr=np.exp(x)
    lines=[f'L1 ac sk0 {l}n',f'Rloss sk4 mid {dc}',f'Cpar ac mid {c}p',f'Rhp ac mid {rp}']
    for i,(r,p) in enumerate(zip(rr,poles)):
        lines.extend([f'Rskin{i} sk{i} sk{i+1} {r}',f'Lskin{i} sk{i} sk{i+1} {r/p}'])
    return '\n'.join(lines)+'\n',l
if __name__=='__main__':model()
