"""Pulse versus external loading. Use Rev X's existing ngspice testbench."""
import csv
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from simulate import here, run

def cases():
    for length in (.3,1,3,5):
        for r in (48,50,52):
            yield ('load',length,50,r,0,.5,.5,10)
        for z in (48,52):
            yield ('line',length,z,50,0,.5,.5,10)
    for c in (1,3,10):
        yield ('input',1,50,50,c,.5,.5,10)
    for l,c in ((.25,.25),(1.5,1.5),(2,.3),(.3,2)):
        yield ('launch',1,50,50,0,l,c,10)
    for z,r in ((48,52),(52,48)):
        yield ('combined',3,z,r,3,1.5,1.5,10)
        yield ('fine',3,z,r,3,1.5,1.5,5)
    yield ('fine',1,50,50,0,.5,.5,5)
    yield ('double50',1,50,25,0,.5,.5,10)
    for r in (49.5,50.5):
        yield ('precision',3,50,r,0,.5,.5,10)

    yield ('fineInput',1,50,50,10,.5,.5,5)

def measure(item):
    variant,case=item
    group,length,z,r,c,lx,cx,step=case
    params=dict(dual=1) if variant=='Dual' else {}
    params.update(Rscope=r,Lcontact=f'{lx}n',Ccontact=f'{cx}p',step=step)
    result=run(('external',params),line=(length,z,c))
    if result is None:
        raise RuntimeError(f'Incomplete transient: {variant} {case}')
    m,t,y=result
    k=np.argmin(y)
    t=t-t[k]
    assert t[0]<-4 and t[-1]>=100 and np.isfinite(m).all()
    tail=(t>=8)&(t<=100)
    a,b=np.argmin(y[tail]),np.argmax(y[tail])
    sample=np.interp(grid,t,y)
    return ([variant,*case,-m[0],m[1],m[4],np.max(y[t<0]),y[tail][a],t[tail][a],y[tail][b],t[tail][b],m[6]],sample)

def plotted(row):
    _,series,length,_,load,cap=row[:6]
    return ((series=='load' and (length==3 or (length==1 and load==50)))
            or (series=='input' and cap in (3,10)))

grid=np.arange(-400,10001)*.01
if __name__=='__main__':
    jobs=[(v,c) for c in cases() for v in ('Standard','Dual')]
    names='variant series length_m line_ohm load_ohm input_pF launch_nH launch_pF step_ps peak_mV width_ns reverse_mV prepositive_mV min8_mV tmin_ns max8_mV tmax_ns Q1_mA'.split()
    traces={}
    with ThreadPoolExecutor(5) as pool,(here/'cable.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(names)
        for i,(row,y) in enumerate(pool.map(measure,jobs)):
            w.writerow([round(float(x),6) if isinstance(x,float) else x for x in row])
            f.flush()
            if plotted(row):
                traces[f'case{i:02d}']=y
            print(i,*row[:5],round(row[9],2),flush=True)
    np.savez_compressed(here/'cable-traces.npz',ns=grid,**traces)
