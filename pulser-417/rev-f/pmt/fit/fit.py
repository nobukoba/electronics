"""PMT fit with ngspice. Python 3.10+, numpy 2, Pillow for plot.py."""
from pathlib import Path
import csv, os, subprocess, tempfile, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
D=Path(__file__).resolve().parent
src=(D.parent/'pmt.cir').read_text().split('.tran')[0]
grid=np.arange(-300,1501)*.01
def measure(x,y):
    peak=y.max()
    def cross(a):
        j=np.flatnonzero(np.diff((y>=a*peak).astype(int)))
        assert len(j)==2,(peak,a,j)
        return x[j]+(a*peak-y[j])*np.diff(x)[j]/np.diff(y)[j]
    l,h,r=map(cross,(.1,.5,.9))
    return np.array([peak,h[1]-h[0],r[0]-l[0],l[1]-r[1],np.trapezoid(np.maximum(0,y),x)/50,h[0]])
def aligned(x,y,m):return np.interp(grid+m[-1],x,y)
# Emission model: choose the fast exponent to reproduce 2.50 ns light FWHM.
def target():
    t=np.arange(0,40,.01)
    lo,hi=.01,1.
    for _ in range(24):
        a=(lo+hi)/2
        light=np.exp(-t/2.1)-np.exp(-t/a)
        if measure(t,light)[1]>2.5:hi=a
        else:lo=a
    sigma=1/(np.sqrt(2*np.log(10))-np.sqrt(-2*np.log(.9)))
    z=np.arange(-400,401)*.01
    pulse=np.convolve(light,np.exp(-.5*(z/sigma)**2))
    pulse*=100/pulse.max()
    t=np.arange(len(pulse))*.01-4
    m=measure(t,pulse)
    return m,aligned(t,pulse,m),a,sigma
ref,goal,tau,sigma=target()
def metrics(t,v):
    b=v[0]
    y=b-v
    m=measure(t,y)
    trace=aligned(t,y,m)
    rms=np.mean((goal-trace)**2)**.5
    score=np.sqrt((rms/10)**2+((m[0]-100)/5)**2+((m[1]-ref[1])/.5)**2+((m[2]-ref[2])/.5)**2+((m[3]-ref[3])/.6)**2)
    return np.r_[m,v.min(),rms,score],trace
def case(r2=56,r5=560,r6=56,c9=82,bat=3):
    return dict(R2=r2,R5=r5,R6=r6,C9=c9*1e-12,BAT=bat)
def batch(args):
    rows,step=args
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        lines=[src,'.control','set noaskquit','set numdgt=10']
        for i,row in enumerate(rows):
            for k,x in dict(BAT=3,TPD=3.5e-9,VTFR=.56167,RON=15).items():
                lines.append(f'alterparam {k}={row.get(k,x):.12g}')
            lines.append('reset')
            for k,x in row.items():
                if k not in ('BAT','TPD','VTFR','RON'):lines.append(f'alter {k}={x:.12g}')
            lines.extend([f'tran {step}p 48n',f'wrdata t{i} v(scope)','destroy all'])
        (p/'run.cir').write_text('\n'.join(lines+['quit','.endc','.end','']))
        proc=subprocess.run([os.environ.get('NGSPICE','ngspice'),'-n','-b','-o','log','run.cir'],cwd=p,timeout=150,stdout=subprocess.DEVNULL)
        log=(p/'log').read_text(errors='replace')
        if proc.returncode or 'error' in log.lower() or 'failed' in log.lower():raise RuntimeError(log[:950]+log[-350:])
        result=[]
        for i in range(len(rows)):
            t,v=np.loadtxt(p/f't{i}').T
            assert t[-1]>47.99e-9
            result.append(metrics(t*1e9,v*1000))
        return result
def run(rows,step=15):
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=[r for group in pool.map(batch,[(rows[i:i+24],step) for i in range(0,len(rows),24)]) for r in group]
    a,b=zip(*results)
    return np.array(a),np.array(b)
def save(name,header,rows):
    with (D/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:w.writerow([round(float(v),6) if isinstance(v,(np.floating,float)) else v for v in row])
fields='swing_mV fwhm_ns lead_ns return_ns charge_pC half_ns peak_mV rms_mV score'
if __name__=='__main__':
    print('reference',ref,tau,sigma,flush=True)
    candidates=[x for x in itertools.product([0.1,10,33,56,100],[470,510,560,620,680,750,820],[47,51,56,62],[18,22,33,39,47,56,68,75,82,91,100]) if 45<=1/(1/(x[1]+15)+1/x[2])<=55]
    print(len(candidates),flush=True)
    a,_=run([case(*x) for x in candidates])
    idx=a[:,-1].argsort()
    save('search.csv','R2 R5 R6 C9_pF '+fields, [list(candidates[i])+list(a[i]) for i in idx])
    for i in idx[:6]:print(candidates[i],a[i])
