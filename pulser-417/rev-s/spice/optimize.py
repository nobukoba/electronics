"""Rev S. Run with TI_MODELS, NGSPICE per rev-k/spice."""
import sys,csv,itertools
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'rev-k/spice'))
import run
orig=run.deck
def deck(v,bat=3,port=2,stray=.50,scale=1,step=20,extra=0,vreg=2.5,headroom=.05):
    # Supply sensitivity only. Ideal tracking, explicit headroom and series resistance.
    s=orig(v,bat,port,stray,scale,step,extra)
    s=s.replace('Rev K','Rev S').replace('Rsw raw vp 0.1',f"""Rsw raw vin 0.1
C13 vin 0 10u
Iq vin 0 25n
Breg reg 0 V=max(0,min({vreg},v(vin)-{headroom}))
Rreg reg vp 0.25
Bload vin 0 I=max(0,i(Breg)*(-1))
Ct6 clk vp .15p
Ct7 delay vp .15p
Ct8 inv vp .15p
Lpkg drv pin 1n""").replace('Vtime sense 0 PULSE({BAT}',f'Vtime sense 0 PULSE({min(vreg,bat-headroom)}')
    import re
    s=re.sub('LC11 drv .*?Cstray',f'R9 pin post {v[4]}\nCpin pin vp .55p\nCstray',s,flags=re.S)
    return s.replace('Cstray drv','Cstray post').replace('R7 drv','R7 pin').replace('LC10 drv','LC10 post')
run.deck=deck
run.goal*=8
previous=(10,820,1,33,22,10,1)
def sweep(name,cases):
    with (root/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R5 R6 C9 C10 R9 R8 C12 cell jack_nH drv_p ESL_scale ps mid_p reg headroom magnitude_mV FWHM_ns fall_ns recovery_ns charge_pC RMSE_mV reverse_mV crosses'.split())
        for (v,*args),(metrics,_) in zip(cases,pool.map(run.sim,cases)):
            w.writerow([*v,*args,*np.round(metrics,6)])
            f.flush()
if __name__=='__main__' and '--search' in sys.argv:
    options=[(10,b,c,33,22,10,1) for b,c in itertools.product([470,560,680,820,1000,1200,1500,1800,2200],[1,2,3.9])]
    sweep('search.csv',[(v,3,2,.50,1,5,0,2.5,.05) for v in options])
    options=[(a,b,1,33,22,j,1) for a,j in [(15,15),(10,22),(22,10),(15,22),(22,15)] for b in [470,680,820,1000,1500,2200]]
    sweep('trim.csv',[(v,3,2,.50,1,5,0,2.5,.05) for v in options])
    sys.exit()
chosen=(22,1000,1,33,22,10,1)
if __name__=='__main__':
    (root/'regulated.cir').write_text(deck(chosen,3,step=5))
    cases=[(v,b,2,.50,1,5,0,2.5,.05) for v in (previous,chosen) for b in (2.4,2.5,2.6,2.7,3,3.2)]
    cases.extend((chosen,3,2,.50,1,5,0,e,.05) for e in (2.4625,2.5375))
    cases.extend((chosen,2.7,2,.50,1,10,0,2.5,h) for h in (.02,.1,.2,.31))
    cases.extend((chosen,3,j,d,l,10,e,2.5,.05) for j,d,l,e in itertools.product([1,3],[.3,1],[.5,1.5],[0,.3]))
    sweep('sensitivity.csv',cases)
    rng=np.random.default_rng(417)
    choices=[tuple(np.array(chosen)+rng.uniform(-1,1,7)*[.22,10,.25,1.65,.22,.10,.25]) for _ in range(24)]
    sweep('tolerance.csv',[(v,3,2,.50,1,10,0,e,.05) for v in choices for e in (2.4625,2.5,2.5375)])
    signals=[run.sim((v,3,2,.50,1,5,0,2.5,.05))[1] for v in (previous,chosen)]
    np.savetxt(root/'profiles.csv',np.c_[run.x,-run.goal,-signals[0],-signals[1]],delimiter=',',header='ns,PM4_mV,S_820_mV,S_1000_mV',comments='',fmt='%.5f')

