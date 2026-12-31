# Slow VIN ramps, hysteresis and restart delay only. U1 EN decision uses 50% logic convention.
from y3_power import simulate
from pathlib import Path
import csv,numpy as np,itertools
dst=Path(__file__).resolve().parents[1]/'timing/Y4/board'
def check(job):
    threshold,hys,delay,cell,r=job
    # Approximate steady load: R12 bias plus other electronics. 10uF initially discharged.
    s=f'''TLV803S functional model. Not a TI macromodel
Vbat cell 0 PWL(0 0 1m {cell} 350m {cell} 370m 2.75 440m 2.75 460m 2.95 500m 2.95 520m {cell} 920m {cell})
Rb cell vin {r}
C13 vin 0 10u
Bload vin 0 I=0.00064*min(1,max(0,v(vin)/2.6))
Bldo vp 0 V=min(2.5,max(0,v(vin)-.05))
Vone one 0 1
Sdetect good 0 0 vin det
.model det SW(Ron=1 Roff=1e10 Vt=-{threshold+hys/2} Vh={hys/2})
Rpull one good 1k
Bchg 0 timer I=(v(good)>.5 && v(timer)<1.1) ? {1e-6/delay} : 0
Cdelay timer 0 1u
Sclr timer 0 0 good reset
.model reset SW(Ron=1 Roff=1e12 Vt=-.5 Vh=.05)
Sout en 0 0 timer clamp
.model clamp SW(Ron=150 Roff=1e10 Vt=-1 Vh=.00001)
R4 vp en 100k
C6 en 0 100n
.tran 100u 920m
.control
set numdgt=12
run
wrdata samples v(vin) v(good) v(timer) v(en) v(vp)
quit
.endc
.end
'''
    t,v,g,cap,en,vp=simulate(s,stop=.920)
    edges=lambda a: ' '.join(f'{tt*1000:.4f}' for tt in t[1:][np.diff(a)])
    high=en>1.25
    return [*job,v[np.argmin(abs(t-.34))],edges(g>.5),edges(high),int(high[np.argmin(abs(t-.34))]),int(high[(t>.38)&(t<.5)].any()),int(high[-1])]
if __name__=='__main__':
    with (dst/'monitor.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('threshold_V hyst_V delay_s cell_V ESR vin340_V detector_edges_ms EN_edges_ms on340 low_on on920'.split())
        for a in itertools.product((2.87,2.93,2.99),(.04,),(.12,.2,.28),((3.2,10),(3.,15),(2.9,40),(2.8,60))):
            w.writerow(check((*a[:3],*a[-1])))
