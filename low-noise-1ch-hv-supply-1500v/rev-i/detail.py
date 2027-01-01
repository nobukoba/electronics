"""Assess switching ripple separately from envelope drift, plus short startup probes."""
from model import build,p,cf,csv,bisect,math
def trial(arg):
    from engine import run,vector
    n,phase,dt,ms,extra,k,cold=arg
    s=build(7,phase,5,False,ms,dt,extra,10,k)
    if cold:s='\n'.join(line for line in s.splitlines() if not line.startswith('.ic '))+'\n'
    (p/(n+'.cir')).write_text(s,encoding='ascii')
    run(s)
    t=vector('time');h=vector('hv');i=vector('i(lr)');u=vector('i(vin)')
    assert t[-1]>=ms*.001-1e-10
    start=bisect.bisect_left(t,t[-1]-1e-4)
    m=bisect.bisect_left(t,t[-1]-.002)
    a=h[start];b=h[-1]
    r=[(h[j]-a)-(b-a)*(t[j]-t[start])/(t[-1]-t[start]) for j in range(start,len(t))]
    with (p/(n+'-wave.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['t_us','HV_V','residual_mV','primary_A'])
        for j in range(start,len(t)):
            w.writerow([round((t[j]-t[-1])*1e6,6),round(h[j],8),round(1e3*r[j-start],6),round(i[j],5)])
    return [n,phase,dt,ms,extra,k,int(cold),b,(max(h[m:])-min(h[m:]))*1e3,(b-a)*1e3,(max(r)-min(r))*1e3,max(map(abs,i)),-min(u),max(vector('kill'))]
if __name__=='__main__':
    jobs=[('cold30',30,40,.5,0,.998,True),('cold124',124.5,40,.5,0,.998,True),('cold10',10,40,.5,0,.998,True),
          ('base',124.5,40,5,0,.998,False),('tight',124.5,20,5,0,.998,False),('coupled',124.5,40,5,20,.998,False),('leak',124.5,40,5,0,.995,False)]
    with cf.ProcessPoolExecutor(6) as pool,(p/'detail.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('case phase_deg step_ns ms extra_fF k cold HV_end_V last2ms_or_less_mVpp drift_100us_mV detrended_100us_mVpp peak_primary_A peak_USB_A maxkill'.split())
        for r in pool.map(trial,jobs):w.writerow(r);f.flush();print(r,flush=True)

