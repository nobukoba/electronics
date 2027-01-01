"""Python + ngspice 41 + numpy. Compare input filters at fixed source/load."""
import subprocess,tempfile,csv,shutil
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parents[1]/'study'
exe=shutil.which('ngspice_con') or shutil.which('ngspice')
def run(mode,ramp,k,l,rs):
    # Per-capacitor ESL and ESR assumptions, effective C as fraction of printed value.
    def cap(i,node,c,r=.015,esl=.8):
        return f'R{i} {node} a{i} {r}\nL{i} a{i} b{i} {esl}n\nC{i} b{i} 0 {c*k}u\n'
    deck=f"""SG32 Q12 sensitivity study
V1 src 0 dc 5 ac 1 PWL(0 0 {ramp}u 5)
Rs src cable {rs}
Lcable cable raw 300n
Iload o 0 dc 1 PWL(0 0 1.1m 0 1.15m 0.25 1.4m 0.25 1.401m 1 1.7m 1 1.701m 0.25)
"""
    if mode=='old':deck+='Rwire raw o 0.001\n'
    else:
        deck+=cap(71,'raw',10)+f'R4 raw m .016\nL4 m o {l}u\nCp m o 4p\n'
        if mode=='damped':deck+='R36 o damp .22\n'+cap(72,'damp',22,.012,1.3)
    for i in [8,10,12]:deck+=cap(i,'o',10)
    deck+=""".control
set wr_singlescale
op
print v(o) > op.txt
ac dec 100 100 100Meg
wrdata ac.txt db(v(o))
tran 20n 2m
wrdata tr.txt v(o) i(v1)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);(d/'input.cir').write_text(deck)
        subprocess.run([exe,'-b','input.cir'],cwd=d,stdout=subprocess.DEVNULL,check=True)
        f,g=np.loadtxt(d/'ac.txt').T;t,v,i=np.loadtxt(d/'tr.txt').T
        dc=float((d/'op.txt').read_text().split('=')[-1])
    return [mode,ramp,k,l,rs,dc,*np.round([g.max(),f[g.argmax()],*np.interp([1e5,1e6,2.2e6,1e7],f,g),v.max(),-i.min(),min(v[t>0.0014])],4)]
with (out/'filter.csv').open('w',newline='') as h:
    w=csv.writer(h);w.writerow('mode ramp_us C_factor L_uH Rs_ohm dc1A_V peak_dB peak_Hz dB100k dB1M dB2M2 dB10M vmax_V Ipk_A step_min_V'.split())
    for condition in [(1000,.5,1,.1),(1,.5,1,.1),(1000,.25,1.3,.05),(1000,1,.7,.2)]:
        for m in ['old','LC','damped']:
            row=run(m,*condition);w.writerow(row);print(*row,flush=True)
