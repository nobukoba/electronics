from pathlib import Path
import os,sys,tempfile,subprocess,shutil,csv,concurrent.futures,re
import numpy as np
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parents[1]/'rev-v/spice'))
from opt import run
s=(base/'standard.cir').read_text()
fields='R_L2 R6 C9 C10 R9 L1 C12 R2 C2 R7 C7'.split()
nom=np.array([10,3900,6.8,27,18,82,1,1000,22,22000,4.7])
tol=np.array([.1,39,.25,1.35,.18,1.64,.25,10,1.1,220,.47])
def test(case,observe=None):
    name,ps,end,rt,v=case
    deck=s.replace('10p 1u',f'{ps}p {end}n').replace('reltol=0.003',f'reltol={rt}')
    for k,val in zip(fields,v):
        deck,n=re.subn(rf'(?m)^({k} \S+ \S+ )([\d.]+)',lambda m:m[1]+f'{val:.7f}',deck)
        assert n==1,k
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        for k in ('132','38'):shutil.copy(run.models/('SN74LVC1G'+k+'.cir'),p)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        (p/'run.cir').write_text(deck)
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,stdout=subprocess.DEVNULL)
        t,y,i=np.loadtxt(p/'samples.tsv',usecols=(0,1,3)).T
        t*=1e9
        key=[name,ps,end,rt,*v]
        if t[-1]<end-.001:
            print(name,'failed',t[-1],flush=True)
            return key+[t[-1]]
        a=(y[0]-y)*1000
        if observe is not None:observe(t,a)
        j=np.argmax(a)
        assert 600<a[j]<1000,(name,a[j])
        m=run.measure(t,a)
        front=a[:j+1]
        tail=a[j:]
        vals=[*m[:4],max(np.maximum.accumulate(front)-front),max(tail-np.minimum.accumulate(tail)),i.max()*1000]
        for lo,hi in [(20,50),(50,100),(100,200),(200,500),(500,1000)]:
            b=a[(t-t[j]>=lo)&(t-t[j]<hi)]
            vals.extend([min(-b),max(-b)] if len(b) else [np.nan]*2)
        print(name,np.round(vals,3),flush=True)
        if name=='long5us':
            for lo,hi in [(1000,2000),(2000,3000),(3000,4900)]:
                b=-a[(t-t[j]>=lo)&(t-t[j]<hi)]
                print(lo,hi,min(b),max(b),flush=True)
        if name.startswith('long'):
            np.savetxt(base/(name+'.csv'),np.c_[t-t[j],-a][::(40 if name=='long5us' else 5)],delimiter=',',header='since_peak_ns,out_mV',comments='',fmt='%.7g')
        return key+[t[-1],*vals]
if __name__=='__main__':
    if '--extended' in sys.argv:
        test(('long5us',15,5000,.003,nom))
        sys.exit()
    cases=[('long',10,1000,.003,nom),('long2',5,1000,.001,nom),('ref',1,46,.001,nom),('mid',5,250,.003,nom)]
    cases+=[(f'mc{i}',10,150,.003,nom+tol*d) for i,d in enumerate(np.random.default_rng(417).uniform(-1,1,(32,len(nom))))]
    with (base/'spread.csv').open('w',newline='') as f,concurrent.futures.ThreadPoolExecutor(4) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case','ps','end_ns','reltol',*fields,*'reached_ns peak_mV width_ns fall_ns recovery_ns reverse_mV rebound_mV current_mA'.split(),*[f'{k}{t}' for t in (20,50,100,200,500) for k in ('min','max')]])
        for row in pool.map(test,cases):w.writerow(row);f.flush()
