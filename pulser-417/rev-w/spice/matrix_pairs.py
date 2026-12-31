from matrix_waves import *
def compare(case):
    idx,config,v=case
    sim.s=(base/'matrix.cir').read_text().replace('10p 160n','10p 1u')
    name='longMxswap' if idx==0 and config=='swap' else 'mc'
    result=test((name,10,160,.003,v))
    return [idx,config,*result[4:29]]
if __name__=='__main__':
    jobs=[]
    for i,draw in enumerate([np.zeros(len(nom)),*np.random.default_rng(417).uniform(-1,1,(12,len(nom)))]):
        v=nom+tol*draw
        jobs.append((i,'W',v.copy()))
        v[0],v[4]=v[4],v[0]
        jobs.append((i,'swap',v.copy()))
    with ProcessPoolExecutor(4) as pool,(base/'matrix-pairs.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['pair','circuit',*fields,*'reached_ns depth_mV width_ns fall_ns recovery_ns reverse_mV rebound_mV U3_mA min20 max20 min50 max50 min100 max100'.split()])
        for row in pool.map(compare,jobs):
            w.writerow(row);f.flush()
            assert row[13]>159.99,row
