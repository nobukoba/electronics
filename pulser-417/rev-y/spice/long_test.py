from simulate import *
with (here/'long.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('variant from_ns to_ns min_mV max_mV'.split())
    for label,params in [('Standard',dict(long=1)),('Dual',dict(long=1,dual=1))]:
        m,t,v=run(('ring',params),line=(1,50,0))
        t-=t[v.argmin()]
        for a,b in [(15,50),(50,100),(100,500),(500,1450)]:
            q=v[(t>=a)&(t<b)]
            w.writerow([label,a,b,min(q),max(q)])
