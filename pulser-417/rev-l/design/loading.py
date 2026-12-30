"""Probe loading sensitivity. Use Rev K's TI model configuration."""
import sys,os,tempfile,subprocess,shutil,csv
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'rev-k/spice'))
from run import deck,models,measure
def simulate(pad,probe,pf):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for k in ('132','38'):
            shutil.copy(models/('SN74LVC1G'+k+'.cir'),p)
        nodes=['clk','delay','inv','drv']
        extra=''.join(f'Ct{i} {n} vp {pad}p\n' for i,n in enumerate(nodes)) if pad else ''
        if probe:extra+=f'Cp {probe} vp {pf}p\n'
        net=deck((180,120,10,3.9,22,330,1),3,step=10).replace('.options',extra+'.options').replace('v(diff) v(clk) v(inv) v(drv)','v(diff) v(clk) v(delay) v(inv) v(drv) v(vp)')
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,clk,delay,inv,drv,v=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7,9,11]]
        assert t[-1]>57e-9
        t*=1e9
        swing,width,*_=measure(t,(y[0]-y)*1000)
        def edge(a):
            idx=np.where(np.diff((a>v/2).astype(int)))[0]
            return t[idx[0]] if len(idx) else np.nan
        return np.round([swing,width,*[edge(a)-edge(clk) for a in (delay,inv,drv)]],4)
with (root/'docs/loading.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('assumed_pF_each_TP6_to_9 probe extra_pF amplitude_mV FWHM_ns DELAY_ns INV_ns DRV_ns'.split())
    for a,n,c in [(0,'',0),(.15,'',0),(.4,'',0)]+[(.15,n,c) for n in ('clk','delay','inv','drv') for c in (1,10)]:
        w.writerow([a,n,c,*simulate(a,n,c)])

