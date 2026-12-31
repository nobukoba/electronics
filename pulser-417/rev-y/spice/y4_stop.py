# Autonomous oscillator + voltage detector in its asserted or already-released state.
from y4_board import *
from y3_power import simulate
def check(job):
    temp,event,threshold,ron=job
    stop=235 if event<=0 else event+160
    v0=2.4 if event==-2 else 2.8 if event<0 else 3.18
    raw=active(3,-1,'nom',0,(dst/'0.25.inc').read_text())
    raw=raw.replace("0 vin UV\n","0 vin UV "+("OFF" if event>=0 else "ON")+"\n")
    drop=f'{event}u {v0} {event+10}u 2.78' if event>0 else ''
    raw=raw.replace('Vbat cell 0 {BAT}',(f'Vbat cell 0 PWL(0 {v0} {drop})' if event>0 else f'Vbat cell 0 {v0}')).replace('Rb cell raw 15','Rb cell raw 1')
    raw=raw.replace('Vt=-2.95',f'Vt=-{threshold+.020}').replace('Ron=150',f'Ron={ron}')
    raw=re.sub('Vtime sense .*','R1 clk sense 100k\nC1 sense 0 1n',raw)
    rail=2.50 if event!=-2 else 2.35
    raw=re.sub(r'(?m)^(Tcable .*)$',r'\1 REL=2 ABS=1',raw)
    s=raw.split('.options')[0]+f'''.options method=gear temp={temp} reltol=.003 trtol=7
.ic v(vin)={v0} v(en)={rail if event>=0 else .0037} v(sense)={rail}
.tran 3n {stop}u 0 3n
.control
save v(vin) v(en) v(diff) v(clk) v(logic)
set numdgt=12
run
wrdata samples v(vin) v(en) v(diff) v(clk) v(logic)
quit
.endc
.end
'''
    t,vin,en,y,clk,logic=simulate(s,stop=stop*1e-6,timeout=700)
    t*=1e6
    k=np.flatnonzero(vin<threshold) if event>0 else np.array([])
    crossing=t[k[0]] if k.size else None
    def up(x,lev):
        return t[np.flatnonzero((x[1:]>lev)&(x[:-1]<=lev))+1]
    hits=up(-y,.01)
    drives=up(logic,rail/2)
    fmt=lambda a:' '.join(f'{x:.6f}' for x in a)
    after=(crossing or 0)+50
    return [*job,vin[-1],en[-1],crossing,len(hits),len(drives),fmt(hits),fmt(drives),sum(hits>=after) if event else '',min(y[t>=after])*1e3 if event else '']
if __name__=='__main__':
    jobs=[(t,e,2.93,150) for t in (0,25,70) for e in [0,35,120,-1,-2]]
    jobs.extend((25,35,thr,r) for thr in (2.87,2.99) for r in (50,300))
    batch('../Y4/board/stop_checked.csv',check,jobs,'temp event_us threshold Ron final_vin final_en vin_cross_us hits drives hits_us drives_us after_50us_hits after_50us_min_mV')
