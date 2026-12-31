from y3_train import *
import y3_train as tr, y3_power as pw
tr.std=pw.std=(*std[:7],15,*std[8:])
def accelerated(s,**kwargs):
    if 'Vsteps' in s:s=s.replace('.tran 50n 16m','.tran 500n 16m 14.95m 500n')
    return simulate(s,**kwargs)
pw.simulate=accelerated
def save(name,header,fn,jobs):
    with ThreadPoolExecutor(5) as pool,(dst/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('temp maxstep_ns rail_V cable_m clk_us samples logicmax_V min_mV max_mV hits collector_V max_early_step_ns'.split() if header=='train.csv' else next(csv.reader((dst/header).open())))
        for row in pool.map(fn,jobs):
            if fn is safe:w.writerow(row)
            else:w.writerows(row)
            f.flush()
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        a=pool.submit(save,'train15.csv','train.csv',guarded,[(t,5,2.5,3) for t in (70,25,0)])
        b=pool.submit(save,'power15.csv','power.csv',safe,[(v,r,25,10,m) for m in ('rise','verify') for v,r in ((3.2,10),(3,15))])
        a.result()
        b.result()
