"""Read 50 ohm RI Touchstone and synthesize a passive low-pass ladder."""
import numpy as np,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def read(h):
    path=here.parent/'em'/f'sma{h}.s2p'
    assert '# Hz S RI R 50' in path.read_text()
    data=np.loadtxt(path,comments=['!','#'])
    return data[:,0],data[:,1:].copy().view(complex).reshape(-1,2,2).transpose(0,2,1)
def response(f,ps):
    # ABCD normalized to 50 ohms. Each time is RC or L/R.
    a,b,c,d=1,0,0,1
    for j,v in enumerate(ps[:-2]):
        y=2j*np.pi*f*v*1e-12
        if j==2:
            w=2j*np.pi*f*1e-12
            y=y+w*ps[-1]/(1+w*w*ps[-1]*ps[-2])
        if j%2:b,d=b+a*y,d+c*y
        else:a,c=a+b*y,c+d*y
    den=a+b+c+d
    return np.array([[(a+b-c-d)/den,2/den],[2/den,(-a+b-c+d)/den]]).transpose(2,0,1)
def fit(f,s,n=5):
    # Positive values by log coordinates. Regularize poorly observed modes.
    # Last two parameters are L/R and RC for the shunt series LC.
    # Keep its pole above the 3 GHz fitting band.
    prior=np.log(np.r_[np.r_[.5,np.ones(2*n-1),.5]*100/n,45,35])
    x=prior.copy()
    wt=1/np.sqrt(1+(f/1.5e9)**4)
    def residual(x):
        r=(response(f,np.exp(x))-s)*wt[:,None,None]
        return np.r_[r.real.ravel(),r.imag.ravel(),.003*(x-prior)]
    lam=.001
    for i in range(100):
        r=residual(x)
        jac=np.array([(residual(x+u)-r)/1e-5 for u in np.eye(len(x))*1e-5]).T
        step=np.linalg.solve(jac.T@jac+lam*np.eye(len(x)),-jac.T@r)
        new=np.clip(x+step,np.log(.2),np.log(120))
        if new[-2]+new[-1]>2*np.log(52.9):new[-2:]-=(new[-2]+new[-1]-2*np.log(52.9))/2
        if np.linalg.norm(residual(new))<np.linalg.norm(r):
            x=new;lam=max(lam/3,1e-10)
            if np.linalg.norm(step)<1e-7:break
        else:lam*=5
    return np.exp(x)
def net(ps):
    nodes=['out']+[f'em{i}' for i in range(1,len(ps)//2-1)]+['jack']
    lines=['* 50 ohm S fit, port 1 out, port 2 jack, common vp']
    for j,v in enumerate(ps[:-2]):
        i=j//2
        lines.append(f'LEM{i} {nodes[i]} {nodes[i+1]} {v*.05:.10g}n' if j%2 else f'CEM{i} {nodes[i]} vp {v/50:.10g}p')
    lines.extend([f'LES em1 stub {ps[-2]*.05:.10g}n',f'CES stub vp {ps[-1]/50:.10g}p'])
    return '\n'.join(lines)+'\n'
def generate(h):
    f,s=read(h)
    ps=fit(f,s)
    err=abs(response(f,ps)-s)
    print('ps',ps)
    for freq in (.5,1,2,3):print(freq,err[f<=freq*1e9].max(),abs(s[int(freq*100),1,0]))
    print('sigma',np.linalg.svd(response(f,ps),compute_uv=False).max())
    (here/f'sma{h}.inc').write_text(net(ps))
    np.savetxt(here/f'fit{h}.csv',np.c_[f,err.reshape(-1,4)],delimiter=',',header='Hz,err11,err12,err21,err22',comments='',fmt='%.9g')
if __name__=='__main__':
    for h in map(float,sys.argv[1:]):generate(h)
