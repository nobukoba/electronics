"""Receiver crossings from the original unshifted adaptive-step traces."""
from multi_fit import folder
from short_final import selected5,normal,varied5,trial,dest,component,events
from concurrent.futures import ThreadPoolExecutor
import numpy as np,csv,sys,os
out=dest/'stability'
out.mkdir(exist_ok=True)
levels=[5,6,7,8,9,10,11,12,13,15,20,30,50,100]
def measure(t,v):
    assert np.all(np.diff(t)>0) and np.isfinite(v).all()
    hits={r:events(t,v,r) for r in levels}
    a,width,_=hits[10][0]
    b=a+width
    pk=t[v.argmin()]
    assert a<pk<b
    def rate(x):
        j=np.searchsorted(t,x)
        return (v[j]-v[j-1])/(t[j]-t[j-1])
    # A new local low after a reset, excluding the monotonic exit itself.
    loc=np.flatnonzero((v[1:-1]<=v[:-2])&(v[1:-1]<v[2:]))+1
    loc=loc[t[loc]>b]
    low=min(v[loc],default=np.nan)
    return [a-11,a-pk,b-a,rate(a),rate(b),1000*(hits[11][0][0]-hits[9][0][0]),low,
            *[len(hits[r])-1 for r in levels],len(events(t,v,10,2))-1]
def one(item):
    label,job,z,step=item
    deck=((out if label.startswith('grid') else folder)/(label+'.cir')).read_text().replace('wrdata samples','set numdgt=15\nwrdata samples')
    actual,(m,t,v)=trial(job,deck=deck,line_z=z,steps=[k for k in (10,5,2,1) if k<=step],capture=True)
    assert t[-1]>=54.99 and np.isfinite(m).all()
    return [label,job[2],job[3],job[4],z,step,actual,*np.round([-m[0],m[1],m[5],*measure(t,v)],8)]
def batch(name,tasks):
    component(68)
    with ThreadPoolExecutor(int(os.getenv('STABLE_WORKERS','6'))) as pool,(out/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('model case pF term Z0 requested_ps actual_ps peak_mV width_ns positive_mV delay_ns relative_ns below_ns down_mV_ns up_mV_ns span9_11_ps low_after_reset_mV'.split()+[f'extra{r}' for r in levels]+['extra10_h2'])
        for row in pool.map(one,tasks):w.writerow(row);fp.flush()
def nom(label,cap=5,r=50):
    p=list(normal(selected5,label,cap,r))
    p[-1]=True
    return tuple(p)
def paired(labels):
    return [(label,j,50,10) for label in labels for j in [nom(label),*varied5(selected5,label)]]
def loadcases(label):
    return [(label,nom(label,c,r),z,10) for c in [4,5,6,7,8,9,10] for r in (48,50,52) for z in (48,50,52)]
if __name__=='__main__':
    batch('reference',paired(['seven','wide','lemo']))
    batch('loads',loadcases('seven'))
