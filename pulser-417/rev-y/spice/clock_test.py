"""Isolated U1 Schmitt RC loop with terminated output and lumped clock load."""
from concurrent.futures import ThreadPoolExecutor
import os, subprocess, tempfile, shutil, csv
from pathlib import Path
import numpy as np

dest = Path(__file__).resolve().parents[1]/'timing/short5/stability'


def clock(job):
    temp, sign, rail = job
    r, c = 100000*(1+.01*sign), 1+.05*sign
    s = f"""Y1G clock only
.include SN74LVC1G132.cir
Vreg vp 0 PWL(0 0 10u {rail})
R3 out 0 100k
Rterm vp out 50
R4 out en 100k
C6 en 0 1n
XU1 clk sense en vp 0 SN74LVC1G132
R1 clk sense {r}
C1 sense 0 {c}n
Cload clk 0 5p
R2 clk delay 750
C2 delay 0 10p
.options method=gear temp={temp} reltol=0.001
.tran 50n 1.5m
.control
run
wrdata samples v(clk) v(en)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        shutil.copy(Path(os.environ['X_MODELS'])/'SN74LVC1G132.cir',p)
        (p/'run.cir').write_text(s)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','log','run.cir'],
                       cwd=p,check=True,timeout=150,stdout=subprocess.DEVNULL)
        data = np.loadtxt(p/'samples').T
        if data[0,-1]<.00149999 or not np.isfinite(data).all():
            raise RuntimeError((job,(p/'log').read_text(errors='ignore')[-400:]))
    t,y = data[:2]
    high = y > rail/2
    edges = t[1:][high[1:] != high[:-1]]
    times = t[1:][high[1:] & ~high[:-1]]
    periods = np.diff(times[times>.0004])*1e6
    widths = np.diff(edges[edges>.0004])*1e6
    if len(periods)<3:
        raise RuntimeError(('clock stalled',job))
    return [*job,len(periods),*np.round([1000/np.mean(periods),min(periods),max(periods),min(widths)],6)]


if __name__ == '__main__':
    jobs = [(t,sign,v) for t in (0,25,70) for sign,v in [(0,2.5),(-1,2.4625),(1,2.5375)]]
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(clock,jobs))
    with (dest/'clock.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('temp_C RC_sign rail_V periods kHz min_us max_us shortest_level_us'.split())
        w.writerows(rows)
    print(*rows,sep='\n')
