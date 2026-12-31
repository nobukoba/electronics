"""Recheck absolute receiver and logic crossings on the nominal PCB."""
from fab import component_delta,deck,np,out,probe,csv,ThreadPoolExecutor


def run(job):
    version,case,step = job
    src = deck if version=='Y1G' else deck.replace('R7 pin vp 10000','R7 pin vp 5600')
    t,q,z = (0,'nom',48) if case==-1 else (25,'nom',52)
    if case!=-1:
        src=component_delta(deck,case)
        if version=='Y1F':
            import re
            src=re.sub(r'(?m)^R7 pin vp (\S+)',lambda m:'R7 pin vp '+str(float(m[1])*.56),src)
    raw = probe((t,q,z,'gear'),step,src,True,'wave')
    time,v,u,rail = raw
    high = u>rail/2
    edges = time[:-1][high[1:]!=high[:-1]]
    hits = time[:-1][(v[1:]<-10)&(v[:-1]>=-10)]
    print(job,edges,hits,flush=True)
    return raw,[*job,len(hits),len(edges),*edges]


if __name__=='__main__':
    jobs=[(ver,i,s) for ver in ('Y1G','Y1F') for i,s in [(-1,2),(1,10),(1,2)]]
    with ThreadPoolExecutor(3) as pool:
        results=list(pool.map(run,jobs))
    with (out/'edges.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('variant mc requested_ps hits edges t1_ns t2_ns t3_ns t4_ns'.split())
        for _,row in results:
            w.writerow(row+['']*(9-len(row)))
    grid = np.arange(15,55,.005)
    v = [np.interp(grid,a[0],a[1]) for a,_ in results[::3]]
    np.savetxt(out/'cold.csv',np.c_[grid,*v],delimiter=',',header='time_ns,Y1G_mV,Y1F_mV',
               fmt='%.8g',comments='')
