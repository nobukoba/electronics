"""Idealized trip comparison, not an implementation of safety circuitry."""
from pathlib import Path
import os,csv,bisect,concurrent.futures
os.chdir(Path(__file__).resolve().parent)
def trip(bleed):
    from engine import run,vector
    net=Path('hv.cir').read_text().replace('Rload hv 0 {load}','Bload hv 0 I=v(hv)/1.5meg*min(1,max(0,(0.05001-time)/10u))')
    net=net.replace('V=v(amp)*sin','V=(v(latch)<0.5)*v(amp)*sin')
    net=net.replace('.save v(hv)',f"""* Approximate comparator and latch; no reset in this run
Rtrip hv trip 1meg
Ctrip trip 0 10p
Btrip 0 latch I=(v(trip)>1501)*(v(latch)<1)*1m
Clatch latch 0 1n
Rlatch latch 0 1t
Bdump hv 0 I=(v(latch)>0.5)*v(hv)/{bleed}
.save v(latch) v(hv)""")
    Path('trip-'+bleed+'.cir').write_text(net,encoding='ascii')
    run(net)
    t,h,l=map(vector,['time','hv','latch'])
    assert t[-1]>.0799999
    i=bisect.bisect_left(t,.05)
    j=next(q for q in range(len(t)) if l[q]>.5)
    peak=max(h[i:])
    return [bleed,t[j]*1000,h[j],peak,h[-1],peak**2/(float(bleed[:-3])*1e6)]
if __name__=='__main__':
    with concurrent.futures.ProcessPoolExecutor(3) as p:
        results=list(p.map(trip,['1000000meg','1meg','0.33meg']))
    with open('trip.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Rdump_ohm','trip_ms','hv_trip_V','peak_V','end_V','bound_dump_W'])
        w.writerows(results)
    print(results)
