# Diagnostic perturbation only. Keep BOM R2 at 1 kohm.
from simulate import run,here,ThreadPoolExecutor,csv,np
def test(job):
    v,r=job
    opts={'R2':r}
    if v=='Dual':opts['dual']=1
    m,t,y=run(('delay',opts),line=(1,50,0))
    t=t-t[y.argmin()]
    q=(t>=15)&(t<=50)
    return [v,r,*np.round([-m[0],m[1],y[q].min(),t[q][y[q].argmin()],y[q].max()],5)]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(here/'delay_test.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('variant R2_ohm peak_mV width_ns min15_50_mV tmin_ns max15_50_mV'.split())
        w.writerows(pool.map(test,[(v,r) for v in ('Standard','Dual') for r in (820,1000,1200)]))
