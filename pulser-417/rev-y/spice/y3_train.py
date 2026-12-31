from y3_power import *
def train(j):
    temp,dt,rail,line=j
    net=globals()['net'](std,line or 1,block=(dst/'0.2.inc').read_text())
    net=net.split('Vbat')[0]+f'Vrail reg 0 {rail}\nRreg reg vp .25\nCt6'+net.split('Ct6')[1]
    net=re.sub('Vtime .*','R1 clk sense 100k\nC1 sense 0 1n',net)
    if not line:net=re.sub(r'(?m)^Tcable .*$', 'Rline jack front .001',net)
    net=net.split('.options')[0]+f""".options method=gear temp={temp} reltol=.001
.ic v(en)={rail} v(sense)={rail}
.tran {dt}n 235u 0 {dt}n
.control
save v(vp) v(diff) v(clk) v(logic) v(pin)
set numdgt=12
run
wrdata samples v(vp) v(diff) v(clk) v(logic) v(pin,vp)
quit
.endc
.end
"""
    t,vr,y,clk,logic,pin=simulate(net,timeout=1200,stop=.000235)
    def rise(x):return np.flatnonzero((x[:-1]<rail/2)&(x[1:]>=rail/2))+1
    edges=rise(clk)
    print(j,len(edges),flush=True)
    rows=[]
    for n in edges:
        u=(t-t[n])*1e9
        k=(u>-10)&(u<140)
        v=y[k]*1e3
        lo=v<-10
        rows.append([*j,t[n]*1e6,k.sum(),logic[k].max(),min(v),max(v),sum(lo[1:]&~lo[:-1]),np.ptp(pin[k]),max(np.diff(u[k])[u[k][:-1]<20])])
    return rows or [[*j,'NO_CLOCK']]
def guarded(j):
    try:return train(j)
    except Exception as exc:
        print(j,str(exc)[-260:],flush=True)
        return [[*j,'FAILED']]
if __name__=='__main__':
    jobs=[(25,2,2.5,3),(0,2,2.5,3),(70,2,2.5,3),(25,2,2.5,1)]
    import sys
    direct='--direct' in sys.argv
    if direct:jobs=[(t,5,v,0) for t in (0,25,70) for v in (2.5,2.457,2.15)]
    with ThreadPoolExecutor(4) as pool,(dst/('direct.csv' if direct else 'train.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('temp maxstep_ns rail_V cable_m clk_us samples logicmax_V min_mV max_mV hits collector_V max_early_step_ns'.split())
        for rows in pool.map(guarded,jobs):w.writerows(rows);f.flush()
