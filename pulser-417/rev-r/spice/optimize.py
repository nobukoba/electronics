"""Rev R. Run with TI_MODELS, NGSPICE per rev-k/spice."""
import sys,csv,itertools
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'rev-k/spice'))
import run
orig=run.deck
def deck(v,bat=3,port=2,stray=3,scale=1,step=20,extra=0,vreg=2.5,headroom=.05):
    # Supply sensitivity only. Ideal tracking, explicit headroom and series resistance.
    s=orig(v,bat,port,stray,scale,step,extra)
    s=s.replace('Rev K','Rev R').replace('Rsw raw vp 0.1',f"""Rsw raw vin 0.1
C13 vin 0 10u
Iq vin 0 25n
Breg reg 0 V=max(0,min({vreg},v(vin)-{headroom}))
Rreg reg vp 0.25
Bload vin 0 I=max(0,i(Breg)*(-1))
Ct6 clk vp .15p
Ct7 delay vp .15p
Ct8 inv vp .15p
Ct9 drv vp .15p""").replace('Vtime sense 0 PULSE({BAT}',f'Vtime sense 0 PULSE({min(vreg,bat-headroom)}')
    return s
run.deck=deck
run.goal*=8
previous=(220,330,10,3.9,18,220,1)
def sweep(name,cases):
    with (root/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R5 R6 C9 C10 C11 R8 C12 cell jack_nH drv_p ESL_scale ps mid_p reg headroom magnitude_mV FWHM_ns fall_ns recovery_ns charge_pC RMSE_mV reverse_mV crosses'.split())
        for (v,*args),(metrics,_) in zip(cases,pool.map(run.sim,cases)):
            w.writerow([*v,*args,*np.round(metrics,6)])
            f.flush()
if __name__=='__main__' and '--search' in sys.argv:
    coarse=[(r,b,c,d,1,a,e) for r,a in [(10,22),(10,27),(10,33),(15,22),(15,27),(22,15),(22,10),(10,18),(10,15)] for b,c,d,e in itertools.product([330,1000],[3.9,10],[22,27,33,39],[1,3.9])]
    sweep('search.csv',[(v,3,2,3,1,20,0,2.5,.05) for v in coarse])
    options=[(r,b,c,d,f,a,e) for r,a in [(10,10),(10,15),(10,22),(15,10),(22,10),(15,15)] for b,c,d,e,f in itertools.product([1000],[3.9,10],[27,33],[3.9,10,18],[1,10])]
    sweep('fine.csv',[(v,3,2,3,1,20,0,2.5,.05) for v in options])
    trim=[((r,b,3.9,33,1,a,1),3,2,3,1,5,0,2.5,.05) for r,a in [(15,22),(22,15)] for b in [820,910,1000]]
    sweep('trim.csv',trim)
    sys.exit()
chosen=(15,820,3.9,33,1,22,1)
if __name__=='__main__':
    (root/'regulated.cir').write_text(deck(chosen,3,step=5))
    cases=[(v,b,2,3,1,5,0,2.5,.05) for v in (previous,chosen) for b in (2.4,2.5,2.6,2.7,3,3.2)]
    cases.extend((chosen,3,2,3,1,5,0,e,.05) for e in (2.4625,2.5375))
    cases.extend((chosen,2.7,2,3,1,10,0,2.5,h) for h in (.02,.1,.2,.31))
    cases.extend((chosen,3,j,d,l,10,e,2.5,.05) for j,d,l,e in itertools.product([1,3],[1,6],[.5,1.5],[0,.3]))
    sweep('sensitivity.csv',cases)
    rng=np.random.default_rng(417)
    choices=[tuple(np.array(chosen)+rng.uniform(-1,1,7)*[.15,8.2,.25,1.65,.25,.22,.25]) for _ in range(24)]
    sweep('tolerance.csv',[(v,3,2,3,1,10,0,e,.05) for v in choices for e in (2.4625,2.5,2.5375)])
    signals=[run.sim((v,3,2,3,1,5,0,2.5,.05))[1] for v in (previous,chosen)]
    np.savetxt(root/'profiles.csv',np.c_[run.x,-run.goal,-signals[0],-signals[1]],delimiter=',',header='ns,PM4_mV,Q_at_2V5_mV,R_at_2V5_mV',comments='',fmt='%.5f')

