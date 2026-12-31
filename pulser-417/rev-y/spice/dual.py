from corners import cases
from simulate import *
def dual():
    rng=np.random.default_rng(419)
    for name,params in cases():
        d={'dual':1,**params}
        if name=='nom':name='saveDual'
        if name.startswith('mc'):
            d.pop('R_L2')
            d['R6']*=22000/3900
            for k in ('C9','C12','C14'):d[k]=str(10+rng.uniform(-.5,.5))+'p'
            d['L2']=str(rng.uniform(25.65,28.35))+'n'
            d['R10']=rng.uniform(990,1010)
            d['Rcoil2']=rng.uniform(.4,1.8)
            d['Ccoil2']=str(rng.uniform(.045,.09))+'p'
        yield name,d

if __name__=='__main__':
    tests=list(dual())
    fields=sorted(set().union(*(d.keys() for k,d in tests)))
    with ThreadPoolExecutor(5) as pool,(here/'dual.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case',*'peak_mV width_ns fall_ns recovery_ns reverse_mV positive_mV Q1_mA U3_mA collector_min_V base_max_V R11_mA late_min_mV'.split(),*fields])
        for (name,params),result in zip(tests,pool.map(run,tests)):
            assert result is not None,name
            w.writerow([name,*np.round(result,6),*[params.get(k,'') for k in fields]])
            f.flush()
