"""Y1K termination tests. Run in the same environment as simulate.py."""
from simulate import run,here,np,csv,os,ThreadPoolExecutor
import sys,itertools
from pathlib import Path
dest=here.parent/'timing/tests'
circuit=(dest.parent/'keep-r7/Y1K.cir').read_text()
sys.path.insert(0,str(dest))
from thresholds import levels,events
def cases():
    for length,cap,term in itertools.product((1,2,.5,3,1.5),(0,2,1,3,5,.5,10),(50,48,52)):
        yield 'grid',length,cap,term,50,10,{}
def trial(job):
    tag,length,cap,term,z,step,params=job
    pars=dict(params,Rscope=term,step=step)
    for delta in (step,5,2,1):
        if delta>step:continue
        result=run(('rx',dict(pars,step=delta)),line=(length,z,cap),netlist=circuit)
        if result is not None:
            step=delta
            break
    if result is None:raise RuntimeError(job)
    m,t,v=result
    assert np.isfinite(v).all() and np.isfinite(m).all()
    t-=t[v.argmin()]
    q=(t>=0)&(t<90)
    tail=v[q];drop=np.maximum.accumulate(tail)-tail
    late=(t>=15)&(t<90)
    row=[tag,length,cap,term,z,step,-m[0],m[1],m[2],m[3],m[4],m[5],max(drop),t[q][drop.argmax()],min(v[late]),max(v[late])]
    detail=[]
    for hyst in (0,2):
        for r in levels:
            ev=events(t,v,r,hyst)
            assert ev and ev[0][0]<0
            row.append(len(ev)-1)
            for a,b,c in ev[1:]:detail.append([*row[:6],hyst,r,a,a-ev[0][0],b,c])
    if tag=='grid' and term==50 and cap in [0,2,5] and length in [.5,1,2,3]:
        grid=np.arange(-5,80,.01)
        np.savetxt(dest/f'wave-{length}m-{cap}p.csv',np.c_[grid,np.interp(grid,t,v)],delimiter=',',header='ns,mV',comments='',fmt='%.7g')
    return row,detail
def rounded(row):
    return [round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in row]
def report(tests,name):
    dest.mkdir(exist_ok=True)
    with ThreadPoolExecutor(int(os.getenv('RX_WORKERS','6'))) as pool,(dest/(name+'.csv')).open('w',newline='') as f,(dest/(name+'-events.csv')).open('w',newline='') as e:
        w=csv.writer(f,lineterminator='\n');u=csv.writer(e,lineterminator='\n')
        key='case length_m input_pF term_ohm line_ohm step_ps'.split()
        w.writerow(key+'peak_mV width_ns fall_ns recovery_ns preReverse_mV positive_mV rebound_mV rebound_ns min15_90_mV max15_90_mV'.split()+[f'extra_{r}mV_h{h}' for h in (0,2) for r in levels])
        u.writerow(key+'hysteresis_mV threshold_abs_mV crossing_from_peak_ns delay_from_trigger_ns below_ns minimum_mV'.split())
        for i,(row,ev) in enumerate(pool.map(trial,tests)):
            w.writerow(rounded(row));f.flush()
            for x in ev:u.writerow(rounded(x))
            e.flush()
            if i%10==0:print(i,row[:6],row[16:23],flush=True)
if __name__=='__main__':report(list(cases()),'grid')
