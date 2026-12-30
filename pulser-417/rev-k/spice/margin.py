from run import new,sweep,product,root
import numpy as np
candidate=(180,120,10,3.9,22,330,1)
rng=np.random.default_rng(417)
errors=np.vstack((np.zeros(7),rng.uniform(-1,1,(16,7)),[[0,0,0,a,0,0,b] for a,b in product([-1,1],repeat=2)]))
rows=[]
for v in (new,candidate):
    for e in errors:
        values=np.array(v)+e*[v[0]*.01,1.2,.5,.25,1.1,3.3,.25]
        for b,(j,d,l,m) in product([2.7,3,3.2],[(2,3,1,0),(2,1,1.5,.3)]):
            rows.append((values,b,j,d,l,10,m))
sweep(rows,'margin.csv')

