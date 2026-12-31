"""Single CH3 probe at P31...P35. One ideal shunt capacitor at a time."""
import linked as l
import numpy as np,csv,sys,json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
locations=['IN','LP','Q','DRV','NIM']
def run(M,width,node,pf):
    probe=(node,pf) if pf else None
    inc,out,_,_=l.transfer(M,1,2,probe)
    t=l.t
    pulse=3.3*np.clip(np.minimum((t-8)/1.25,(10.5+width-t)/1.25),0,1)
    inp=l.ts(inc[:,2,2]*l.fs(pulse))
    driver,low,high,inv,nom=l.active(inp,(5,.2,.25,.014,.0049),width,probe)
    y=l.ts(out[:,2,6]*l.fs(driver-driver[0])+out[:,2,2]*l.fs(pulse))
    ti=l.hits(y,nom*.1);tf=l.hits(y,nom*.9)
    a,b,c=[l.hits(y,v) for v in [-.2,-.4,-.6]]
    return [width,node,'P3'+str(locations.index(node)+1) if pf else '-',pf,round(high,6),round(min(y),6),len(a),len(b),len(c),
        round(float(b[0]),6) if len(b) else '',round(float(tf[0]-ti[0]),6) if len(ti) and len(tf) else '',
        round(float(ti[-1]-tf[-1]),6) if min(len(ti),len(tf))>=2 else '']
cases=[(w,n,p) for w in (1,20) for n,p in [('none',0)]+[(n,p) for n in locations for p in [.5,1,10]]]
if __name__=='__main__':
    if len(sys.argv)>1:
        print(json.dumps(run(l.readS('MGR-TP-s16p.zip'),*cases[int(sys.argv[1])])))
    else:
        def solve(i):
            for step in ['5','2.5','4','3','2']:
                try:
                    raw=subprocess.check_output([sys.executable,'-B',__file__,str(i)],timeout=25,env=dict(os.environ,TSTEP_PS=step))
                    return json.loads(raw.decode(errors='replace').splitlines()[-1])+[step]
                except Exception as exc:print('retry',i,step,exc,flush=True)
            raise RuntimeError(i)
        with ThreadPoolExecutor(5) as pool,open('probes.csv','w',newline='') as fp:
            writer=csv.writer(fp,lineterminator='\n')
            writer.writerow('width_ns node location pF lp_peak_V min_V hits200 hits400 hits600 arrival_ns lead_ns tail_ns step_ps shift_ps'.split())
            for r in pool.map(solve,range(len(cases))):
                if r[3]==0:baseline=r[9]
                writer.writerow(r+[round(1000*(r[9]-baseline),3) if r[9]!='' else ''])
                fp.flush()
