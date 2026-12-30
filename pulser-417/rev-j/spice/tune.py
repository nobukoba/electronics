"""Run with the official, unmodified TI .cir files, not redistributed."""
from pathlib import Path
import hashlib,itertools,os,subprocess,tempfile,csv,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parent
models=Path(os.environ.get('TI_MODELS',root/'models'))
source=(root/'j.cir').read_text()
initial=(470,56,10,5.6,18)
def deck(vals,bat=3,port=2,stray=3,scale=1):
    r5,r6,c9,c10,c11=vals
    s=source.replace('BAT=3',f'BAT={bat}').replace('front 2n',f'front {port}n').replace('drv vp 3p',f'drv vp {stray}p').replace('0.6n',f'{.6*scale}n')
    for old,new in zip(['match 470','vp 56','rC9 vp 10p','rC10 ac 5.6p','rC11 vp 18p'],[f'match {r5}',f'vp {r6}',f'rC9 vp {c9}p',f'rC10 ac {c10}p',f'rC11 vp {c11}p']):
        assert old in s
        s=s.replace(old,new)
    return s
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
    return np.r_[m[:5],rmse,1000*(y.max()-y[0])],trace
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

labels='R5 R6 C9_pF C10_pF C11_pF BAT Ljack_nH stray_pF ESL_factor swing_mV width_ns lead_ns recovery_ns charge_pC RMSE_mV rebound_mV'.split()
def sweep(cases,file):
    with ThreadPoolExecutor(max_workers=6) as pool,open(root/file,'w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(labels)
        for (v,*args),(m,y) in zip(cases,pool.map(sim,cases)):
            w.writerow(np.round([*v,*args,*m],6))
            fp.flush()
if __name__=='__main__':
    options=itertools.product([270,330,470,560],[51,56,82,91,100,120],[10,18,22],[5.6,6.8,8.2],[10,18,22])
    # shortlist by approximate charge into the load
    def plausible(v):
        r,b,c,d,e=v
        z=50*b/(50+b)
        return 7.3<3*d*z/50<10.4 and 2.25<(r+z)*d*.001<3.6
    sweep([(v,3,2,3,1) for v in options if plausible(v)],'screen.csv')

if __name__=="__main__":
    import tune as t
    cases=[(v,3,2,3,1) for v in t.itertools.product([330,390,430,470,510,560],[56,68,82,100,120,150],[10,18,27,33],[3.9,4.7,5.6],[5.6,10,18,22]) if 7.6<3*v[3]*v[1]/(50+v[1])<9.6 and 1.5<v[0]*v[3]*.001<2.7 and 22<=v[2]+v[4]<=43]
    t.sweep(cases,'extended.csv')
