from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import fit as f
import numpy as np
D=Path(__file__).resolve().parent
f.D=D
t,v=np.loadtxt(D/'pm4.csv',delimiter=',',skiprows=1).T
y=(np.median(v[t<-2])-v)
y*=100/y.max()
f.ref=f.measure(t,y)
f.goal=f.aligned(t,y,f.ref)
print('PM4',f.ref,flush=True)
params=np.loadtxt(D.parent/'search.csv',delimiter=',',skiprows=1)[:,:4]
cases=[f.case(*x) for x in params]
a,_=f.run(cases)
idx=np.argsort(a[:,-1])
f.save('search-pm4.csv','R2 R5 R6 C9_pF '+f.fields,[list(params[i])+list(a[i]) for i in idx])
for i in idx[:4]:print(params[i],a[i])
variants=[f.case(),cases[0],cases[idx[0]]]
values,tr=f.run(variants,5)
print(values)
f.save('results.csv','case '+f.fields,[[n,*r] for n,r in zip(['initial','previous_fit','PM4_fit'],values)])
f.save('traces.csv','ns PM4_mV initial_mV previous_fit_mV PM4_fit_mV',zip(f.grid,-f.goal,*(-tr)))
