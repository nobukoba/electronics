from matrix_waves import *
def evaluate(values):
    c9,c12,r9,l2,step=values
    v=nom.copy()
    v[2],v[6],v[4],v[0]=c9,c12,r9,l2
    sim.s=(base/'matrix.cir').read_text().replace('10p 160n','10p 1u')
    name='tune'
    if values==(5.6,1,18,10,10):name='longMxtrim'
    data=test((name,step,160,.003,v))
    return [*values,*data[15:29]]
if __name__=='__main__':
    jobs=[(c,d,r,l,10) for c,d,r,l in [(5.6,1,18,10),(6.2,1,18,10),(6.8,.5,18,10),(6.8,.1,18,10),(5.6,1,16,12),(5.6,1,20,8.2),(6.8,1,22,6.8),(6.8,1,15,13),(6.8,1,12,16),(6.8,1,10,18)]]
    with ProcessPoolExecutor(3) as pool,(base/'matrix-tuning.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('C9_pF C12_pF R9 L2 timestep_ps reached_ns depth_mV width_ns fall_ns recovery_ns reverse_mV rebound_mV U3_mA min20 max20 min50 max50 min100 max100'.split())
        for row in pool.map(evaluate,jobs):
            w.writerow(row);f.flush()
            assert row[5]>159.99,row
