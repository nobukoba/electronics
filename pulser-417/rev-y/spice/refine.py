"""Causal checks, combined corners and the exact Y1 network used at nominal."""
from timing import *
def variant(network):
    for before,after in [('R2 clk delay 1000','R2 clk delay 560'),('C2 delay 0 22p','C2 delay 0 10p'),('R7 pin vp 22000','R7 pin vp 47000')]:
        assert network.count(before)==1
        network=network.replace(before,after)
    return network.replace('* Rev Y,','* Rev Y1,')
def jobs():
    yield 'Y',base,{},(1,50,0)
    yield 'hold_high',base.replace('XU3 logic inv clk','XU3 logic vp clk'),{},(1,50,0)
    yield 'ideal_drive',base.replace('XU3 logic inv clk vp 0 SN74LVC1G08','Vlogic logic 0 PULSE(0 2.5 17n 1n 1n 25n 1u)'),{},(1,50,0)
    yield 'timing_only',base,dict(R2=560,C2='10p'),(1,50,0)
    y=variant(base)
    (here.parent/'timing/Y1.cir').write_text(y)
    yield 'Y1',y,{},(1,50,0)
    yield 'Y1_grid0.2',variant((here/'Y-sma0.2.cir').read_text()),{},(1,50,0)
    for c in (.5,2,3):yield str(c)+'m',y,{},(c,50,0)
    for z in (48,52):yield str(z)+'line',y,{},(1,z,0)
    yield 'probe2p',y,{},(1,50,2)
    for n,params in list(cases())[2:4]:
        for r in (48,52):
            yield n+str(r),y,dict(**params,Rscope=r),(1,50,0)
    yield 'other_edge',y.replace('50u 100u','65n 200n'),{},(1,50,0)
def test(job):
    label,net,pars,line=job
    m,t,v=run(('test',pars),line=line,netlist=net)
    t-=t[v.argmin()]
    q=v[(t>=0)&(t<45)]
    tail=v[(t>=15)&(t<50)]
    late=v[(t>=55)&(t<120)]
    extra=[np.sum((v[1:]<=-r)&(v[:-1]>-r))-1 for r in (2,5,10,20)]
    return [label,*np.round([-m[0],m[1],m[4],m[5],max(np.maximum.accumulate(q)-q),min(tail),max(tail),min(late),max(late),*extra],6)]
def write_cases(filename,tests):
    with ThreadPoolExecutor(4) as pool,(here/filename).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case peak_mV width_ns preReverse_mV positive_mV rebound_mV min15_50 max15_50 min55_120 max55_120 extra2 extra5 extra10 extra20'.split())
        for r in pool.map(test,tests):
            w.writerow(r)
            f.flush()

if __name__=='__main__':
    all_tests=list(jobs())
    write_cases('diagnosis.csv',all_tests)
    keep=[(label.replace('Y1','Y1K'),net.replace('R7 pin vp 47000','R7 pin vp 22000'),params,line)
          for label,net,params,line in all_tests if 'R7 pin vp 47000' in net]
    write_cases('diagnosis-Y1K.csv',keep)
