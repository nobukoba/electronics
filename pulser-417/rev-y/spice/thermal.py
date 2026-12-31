"""Y1G transient screening. Run from rev-y with local models verified."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, os, re, tempfile, shutil, subprocess
import numpy as np
from coil_fit import model
from corners import cases

root = Path(__file__).resolve().parents[1]
folder = root/'timing/short5/stability'
parts = dict(cases())
deck = (folder/'Y1G/Y1G.cir').read_text().replace('.include coil68.inc', model(68)[0])


def probe(job, step=10):
    temp, q, z, method = job
    s = deck.replace('method=gear temp=25', f'method={method} temp={temp}')
    for k, v in parts[q].items():
        s, n = re.subn(r'\b'+k+r'=\S+', k+'='+str(v), s)
        assert n == 1
    s = s.replace('Z0=50',f'Z0={z}').replace('Rscope front vp 50',f'Rscope front vp {100-z}')
    s = s.replace('wrdata samples.tsv v(diff) i(Vs) v(base) v(pin) i(Vg) i(Vb)',
                  'set numdgt=14\nwrdata samples.tsv v(diff) v(base,src) v(pin,vp) i(Vs) v(logic) v(vp)')
    s = s.replace('.tran 10p',f'.tran {step}p')
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        for f in ('SN74LVC1G08.cir','SN74LVC1G132.cir'):
            shutil.copy(Path(os.environ['X_MODELS'])/f, p)
        (p/'run.cir').write_text(s)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],
                       cwd=p, stdout=subprocess.DEVNULL,check=True,timeout=300)
        if not (p/'samples.tsv').exists():
            raise RuntimeError((p/'run.log').read_text(errors='ignore')[-800:])
        data = np.loadtxt(p/'samples.tsv').T
    t = data[0]*1e9
    if t[-1] < 159.99 or not np.isfinite(data).all():
        if step == 1:
            raise RuntimeError((job,t[-1]))
        return probe(job,{10:5,5:2,2:1}[step])
    v, be, pin, current, logic, rail = data[1::2]*1000
    below = v < -10
    hits = int(np.count_nonzero(below[1:] & ~below[:-1]))
    on = logic > rail/2
    drives = int(np.count_nonzero(on[1:] & ~on[:-1]))
    def ripple(a, b):
        # Residual from a centered 2 ns moving average, suppress slow collector recharge.
        def hf(x):
            y = np.interp(np.arange(a,b,.01),t,x)
            return np.ptp(y[100:-100]-np.convolve(y,np.ones(201)/201,'valid'))
        return [hf(x) for x in (v,be,pin,current)]
    values = [v.min(),v.max(),*ripple(60,110),*ripple(110,160)]
    return [*job,step,hits,drives,*np.round(values,7)]


if __name__ == '__main__':
    jobs = [(t,q,z,'gear') for t in (0,25,70) for q in ('nom','slow','fast') for z in (50,52)]
    jobs += [(t,'nom',50,'trap') for t in (0,25,70)]
    header = 'temp_C Q1 Z0 method step_ps hits drives peak_mV positive_mV'.split()
    header += [f'{x}_pp_{a}' for a in ('60_110ns','110_160ns')
               for x in ('out_mV','vbe_mV','pin_mV','ic_mA')]
    with ThreadPoolExecutor(int(os.getenv('STABLE_WORKERS','6'))) as pool:
        results = []
        for row in pool.map(probe,jobs):
            print(*row,flush=True)
            results.append(row)
    with (folder/'thermal.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(results)
