"""From variants/, use Rev T ngspice environment."""
from pathlib import Path
import sys,csv,itertools
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'spice'))
import optimize as t
run=t.run
def rcdeck(v,*args,**kw):
    s=t.deck(v,*args,**kw)
    if v[5]>40:return s
    return s.replace('R8 ac mid',"""Lpad5 mid pad5 0.35n
Lpad9 pin pad9 0.35n
Lpad1 ac pad1 0.35n
R_L1 pad1 mid""").replace('R5 mid match','R5 pad5 match').replace('R9 pin post','R9 pad9 post')
run.deck=rcdeck
def sweep(name,opts,ps):
    cases=[(tuple(v),3,2,.5,1,ps,0,2.5,.05) for v in opts]
    with (here/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R5 R6 C9 C10 R9 L1_ohm C12 peak_mV FWHM_ns fall_ns recovery_ns charge_pC RMSE_mV reverse_mV crosses rebound_mV'.split())
        for case,(m,y) in zip(cases,pool.map(run.sim,cases)):
            tail=y[np.argmax(y):]
            w.writerow([*case[0],*np.round(m,6),round(max(tail-np.minimum.accumulate(tail)),5)])
            f.flush()
if __name__=='__main__':
    rows=np.loadtxt(here/'linear.csv',delimiter=',',skiprows=1)
    opts=list(map(tuple,rows[:50,:7]))
    opts+=[(a,3900,c,27,r,j,e) for a,j in [(5.1,5.1),(5.1,.03),(.03,5.1),(.03,.03)] for r,c,e in itertools.product([15,22],[1,3.9,10],[3.9,10,18])]
    sweep('search.csv',list(dict.fromkeys(opts)),10)
