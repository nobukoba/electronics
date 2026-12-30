"""Run with the official, unmodified TI .cir files, not redistributed."""
from pathlib import Path
import hashlib,itertools,os,subprocess,tempfile,csv,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parent
models=Path(os.environ.get('TI_MODELS',root/'models'))
source=(root/'old.cir').read_text()
initial=(470,56,10,5.6,18)
def deck(vals,bat=3,port=2,stray=3,scale=1,step=20,extra=0):
    r5,r6,c9,c10,c11=vals[:5]
    s=source.replace('BAT=3',f'BAT={bat}').replace('front 2n',f'front {port}n').replace('drv vp 3p',f'drv vp {stray}p').replace('0.6n',f'{.6*scale}n')
    for old,new in zip(['match 470','vp 56','rC9 vp 10p','rC10 ac 5.6p','rC11 vp 18p'],[f'match {r5}',f'vp {r6}',f'rC9 vp {c9}p',f'rC10 ac {c10}p',f'rC11 vp {c11}p']):
        assert old in s
        s=s.replace(old,new)
    if len(vals)>5:
        r,c=vals[5:]
        s=s.replace('Rev J','Rev K').replace('R5 ac match',f'R8 ac mid {r}\nLC12 mid l12 {scale*.6}n\nRC12 l12 c12 0.1\nC12 c12 vp {c}p\nR5 mid match')
        if extra:s=s.replace('R8 ac',f'Cpad mid vp {extra}p\nR8 ac')
    return s.replace('20p 58n',f'{step}p 58n')
def sim(case):
    vals,*args=case
    net=deck(vals,*args)
    bat=args[0] if args else 3
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for key,digest in [('132','e9cfc3a7587034de3fd4603ca8fd36863ddfd4138c9788b7246cbef9c67f1aba'),('38','3ee500a89fd438a03da61c5b629ebb4680fa7e4f4f2bf4e606494aa71d3a37c4')]:
            n='SN74LVC1G'+key+'.cir'
            data=(models/n).read_bytes()
            assert hashlib.sha256(data).hexdigest()==digest,'TI revision mismatch: '+n
            (p/n).write_bytes(data)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL,timeout=60)
        log=(p/'run.log').read_text(errors='replace')
        assert 'aborted' not in log.lower() and 'Error' not in log,log[-400:]
        t,y,clk,inv,drv=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
    t*=1e9
    assert t[-1]>=57 and np.sum(np.diff((clk>bat/2).astype(int))>0)==1 and drv.min()<.1
    v=1000*(y[0]-y)
    m=measure(t,v)
    trace=f.aligned(t,v,m)
    rmse=np.sqrt(np.mean((trace-goal)**2))
    front=v[:v.argmax()+1]
    reversal=max(np.maximum.accumulate(front)-front)
    n=sum(np.diff((front>=v.max()*.1).astype(int))!=0)
    return np.r_[m[:5],rmse,reversal,n],trace
sys.path.insert(0,str(root.parents[1]/'rev-f/pmt/fit'))
import fit as f
x,goal,previous,simple=np.loadtxt(root.parents[1]/'rev-g/spice/traces.csv',delimiter=',',skiprows=1).T
goal=-goal

def measure(t,v):
    def cross(a):
        j=np.flatnonzero(np.diff((v>=a*v.max()).astype(int)))[[0,-1]]
        return t[j]+(a*v.max()-v[j])*np.diff(t)[j]/np.diff(v)[j]
    l,h,r=map(cross,(.1,.5,.9))
    return np.array([v.max(),h[1]-h[0],r[0]-l[0],l[1]-r[1],np.trapezoid(np.maximum(0,v),t)/50,h[0]])


from itertools import product
old=(560,120,10,3.9,22)
new=(150,120,10,3.9,22,330,2)
def sweep(rows,path):
    with ThreadPoolExecutor(6) as pool,open(root/path,'w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('R5 R6 C9_p C10_p C11_p R8 C12_p Vbat jack_nH stray_p ESL_factor step_ps midExtra_p swing_mV width_ns falling_ns recovery_ns charge_pC RMSE_mV reversal_mV crosses10'.split())
        for (v,*args),(m,y) in zip(rows,pool.map(sim,rows)):
            w.writerow([*v,*(['',''] if len(v)==5 else []),*args,*np.round(m,6)])
            fp.flush()
if __name__=='__main__':
    (root/'smooth.cir').write_text(deck(new,step=5))
    rows=[(v,3,2,3,1,k,0) for v,k in product([old,new],[20,10,5])]
    rows+=[(new,b,j,3,1,20,0) for b,j in product([2.7,3,3.2],[1,2,3])]
    rows+=[(new,3,2,d,l,20,e) for d,l,e in product([1,3,6],[.5,1,1.5],[0,.3])]
    sweep(rows,'sensitivity.csv')
    traces=[sim((v,3,2,3,1,5,0))[1] for v in (old,new)]
    np.savetxt(root/'profiles.csv',np.c_[x,-goal,-traces[0],-traces[1]],delimiter=',',header='ns,PM4_mV,J_mV,K_mV',comments='',fmt='%.6f')
    if '--search' in sys.argv:
        options=[(r,rb,c9,3.9,c11,r8,c) for r,r8 in [(330,180),(330,150),(270,180),(270,150),(180,270),(180,330),(150,330),(270,270)] for rb,c9,c11,c in product([120,150],[10,18,22],[10,18,22],[1,2])]
        sweep([(v,3,2,3,1,20,0) for v in options],'search-full.csv')
    # Tolerance sample (independent uniform component draws), not a yield estimate.
    rng=np.random.default_rng(417)
    delta=np.array([1.5,1.2,.5,.25,1.1,3.3,.25])
    rows=[]
    for v in rng.uniform(-1,1,(32,7)):
        for b in [2.7,3,3.2]:
            rows.append((np.round(new+delta*v,5),b,2,3,1,20,0))
    sweep(rows,'tolerance.csv')
