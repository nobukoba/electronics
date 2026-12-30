import opt
from opt import *
def option(v,*args,**kw):
    s=rcdeck(v[:7],*args,**kw).replace('R5 ','R_L2 ')
    if v[5]<40:s=s.replace('LC12 mid','L14 post la .6n\nR14 la lb .1\nC14 lb vp 6.8p\nLC12 mid')
    return s
opt.deck=option
with (here/'options.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('option layout peak_mV width_ns fall_ns recovery_ns charge_pC rmse_mV U3_mA reverse_mV rebound_mV'.split())
    cases=[]
    for name,v in [('RC',(5.1,22000,1,27,18,1,3.9)),('RLC',rlc)]:
        for layout in ('direct','shared','field'):
            cases.append((name,layout,('option',v+(0,0,0,0),layout,1,3,2.5,1,.55)))
    with run.ThreadPoolExecutor(4) as pool:
        for (name,layout,_),(m,y) in zip(cases,pool.map(simulate,[v[2] for v in cases])):
            w.writerow([name,layout,*np.round(m,6)])
            f.flush()
