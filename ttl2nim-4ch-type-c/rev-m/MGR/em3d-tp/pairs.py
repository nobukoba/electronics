"""Aggregate both ends and both directions of each adjacent physical pair."""
import numpy as np,csv
from measure import spec,traces,db,zones
from compare import out
def name(i):
 return ('IN' if i<8 else 'OUT')+str((i%8)//2+1)
def end(i):return name(i)+('_pcb' if i%2 else '_cable')
groups={}
for j in range(16):
    u,i=traces('full'+str(j+1))
    def S(f):return db(spec(u,i,f*1e6,j))
    f=np.arange(10.,5001.,10.)
    a=S(f)
    for k in zones(j)['adjacent']:
        key=name(min(k,j))+'-'+name(max(k,j))
        p=f[a[k].argmax()]
        near=np.arange(max(p-10,10),min(p+10,5000)+.001,.25)
        z=S(near)[k]
        g=groups.setdefault(key,[])
        g.append([a[k,:100].max(),a[k,:300].max(),z.max(),near[z.argmax()],end(j),end(k)])
rows=[]
for key,g in groups.items():
    assert len(g)==8
    peak=max(g,key=lambda r:r[2])
    rows.append([key,*np.round([max(r[0] for r in g),max(r[1] for r in g),peak[2]],5),*peak[3:]])
assert len(rows)==6
out('pairs.csv','pair max1_dB max3_dB max5_dB peak_MHz from to',rows)
