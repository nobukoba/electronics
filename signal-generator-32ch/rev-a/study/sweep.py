from pathlib import Path
import subprocess,sys,json,numpy as np,csv
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'si32'))
from response import metric
cases=dict(control={},cap4=dict(cl=4),cap3=dict(cl=3),cap2=dict(cl=2),nomZ=dict(scale=1),kel=dict(ck=.75),line=dict(zc=100,rl=100),swing=dict(amp=350),slew=dict(rt=.30),noSkew=dict(shrink=0),combo=dict(cl=3,ck=.75,zc=100,rl=100,scale=1))
def measure(label):
    if '--report' not in sys.argv:
        args=json.dumps(dict(label=label,**cases[label]))
        subprocess.run([sys.executable,str(root.parent/'si32/circuit.py'),'heavy','all',args],check=True)
    res=[]
    for g in [1,2]:
        d=np.load(root/'work'/f'{label}-all-{g}.npz')
        t,v=d['t'],d['v']
        m=[metric(t,x) for x in v]
        vals=v[:,(t>15)&(t<16.5+g)].min(axis=1)
        res.append([label,g,sum(r[0] for r in m),min((r[4] for r in m if r[0]),default=''),int(vals.argmax()),round(max(vals),3)])
    return res
with ThreadPoolExecutor(2) as pool, (root/'sweep.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('variant gap_ns pass min_low100_pass_ns shallowest_ch shallowest_mV'.split())
    for rows in pool.map(measure,cases):w.writerows(rows)
