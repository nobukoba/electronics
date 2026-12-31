# Check C98086 (5% L1) and C148128 (2% L2) endpoints, nominal other inputs.
from simulate import *
tests=[]
for l1 in ('77.9n','86.1n','82n'):
    if l1!='82n':tests.append(('Standard',dict(L1=l1)))
    for l2 in ('26.46n','27.54n','25.65n','28.35n'):
        tests.append(('Dual',dict(dual=1,L1=l1,L2=l2)))
with ThreadPoolExecutor(3) as pool,(here/'alternates.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['variant','L1','L2','peak_mV','width_ns','reverse_mV'])
    for (name,d),m in zip(tests,pool.map(run,tests)):
        assert m is not None
        w.writerow([name,d['L1'],d.get('L2','10R'),*np.round(m[[0,1,4]],4)])
