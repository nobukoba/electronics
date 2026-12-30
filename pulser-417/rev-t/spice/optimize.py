"""Rev T. Run with TI_MODELS, NGSPICE per rev-k/spice."""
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
    s=s.replace('Rev K','Rev T').replace('Rsw raw vp 0.1',f"""Rsw raw vin 0.1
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
    if v[5]>40:
        s=s.replace(f'R8 ac mid {v[5]}',f'''L1 ac coil {v[5]}n
Rloss coil mid 2.86
Cpar ac mid 0.095p
Lpad5 mid pad5 0.35n
Lpad9 pin pad9 0.35n''').replace('R5 mid match','R5 pad5 match').replace('R9 pin post','R9 pad9 post')
    return s.replace('Cstray drv','Cstray post').replace('R7 drv','R7 pin').replace('LC10 drv','LC10 post')
run.deck=deck
run.goal*=8
previous=(22,1000,1,33,22,10,1)
def sweep(name,cases):
    with (root/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R5 R6 C9 C10 R9 R8_or_L1 C12 cell jack_nH drv_p ESL_scale ps mid_p reg headroom magnitude_mV FWHM_ns fall_ns recovery_ns charge_pC RMSE_mV reverse_mV crosses'.split())
        for (v,*args),(metrics,_) in zip(cases,pool.map(run.sim,cases)):
            w.writerow([*v,*args,*np.round(metrics,6)])
            f.flush()
if __name__=='__main__' and '--search' in sys.argv:
    options=[(a,2200,c,d,22,j,e) for a,j in [(10,10),(10,.03),(.03,.03),(.03,10)] for c,d,e in itertools.product([1,3.9,10,18],[22,27,33],[3.9,10,18,33])]
    sweep('search.csv',[(v,3,2,.50,1,15,0,2.5,.05) for v in options])
    options=[(a,b,3.9,27,22,82,3.9) for a,b in itertools.product([.03,3.3,5.1,6.8,8.2,10,12,15],[820,1500,2200,4700])]
    sweep('trim.csv',[(v,3,2,.50,1,5,0,2.5,.05) for v in options])
    sys.exit()
chosen=(5.1,3900,3.9,27,22,82,3.9)
if __name__=='__main__':
    (root/'regulated.cir').write_text(deck(chosen,3,step=5))
    cases=[(v,b,2,.50,1,5,0,2.5,.05) for v in (previous,chosen) for b in (2.4,2.5,2.6,2.7,3,3.2)]
    cases.extend((chosen,3,2,.50,1,5,0,e,.05) for e in (2.4625,2.5375))
    cases.extend((chosen,2.7,2,.50,1,10,0,2.5,h) for h in (.02,.1,.2,.31))
    cases.extend((chosen,3,j,d,l,10,e,2.5,.05) for j,d,l,e in itertools.product([1,3],[.3,1],[.5,1.5],[0,.3]))
    sweep('sensitivity.csv',cases)
    rng=np.random.default_rng(417)
    choices=[tuple(np.array(chosen)+rng.uniform(-1,1,7)*[.051,39,.25,1.35,.22,1.64,.25]) for _ in range(24)]
    sweep('tolerance.csv',[(v,3,2,.50,1,10,0,e,.05) for v in choices for e in (2.4625,2.5,2.5375)])
    signals=[run.sim((v,3,2,.50,1,5,0,2.5,.05))[1] for v in (previous,chosen)]
    np.savetxt(root/'profiles.csv',np.c_[run.x,-run.goal,-signals[0],-signals[1]],delimiter=',',header='ns,PM4_mV,S_mV,T_mV',comments='',fmt='%.5f')

