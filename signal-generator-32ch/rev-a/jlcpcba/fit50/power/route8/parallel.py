import csv,json,math
import numpy as np
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,3,figsize=(15,4.3),layout='constrained')
for prefix in ['../route4/','']:
 g=json.load(open(prefix+'geometry.json'))
 def leg(n):
  pts=[];length=0
  for a,b in zip(g[n],g[n][1:]):
   z=a[2]
   if z!=b[2]:
    length+=abs([0,.838,1.58][z]-[0,.838,1.58][b[2]])
    continue
   d=np.subtract(b[:2],a[:2]);l=np.linalg.norm(d);u=d/l;length+=l
   k=math.ceil(l/.025)
   p=np.array(a[:2])+(np.arange(k)[:,None]+.5)/k*d
   pts.append(np.column_stack([p,np.tile([z*10,*u,l/k],(k,1))]))
   if not prefix:axs[z].plot([a[0],b[0]],[a[1],b[1]],color=('#096a9c' if n[-1]=='P' else '#d05c27'),lw=.82)
  return np.vstack(pts),length
 rows=[]
 for i in range(32):
  a,b=[leg(f'/CH{i:02}_{s}') for s in 'PN']
  total=a[1]+b[1];p=0
  for x,y in [(a[0],b[0]),(b[0],a[0])]:
   ds,q=cKDTree(y[:,:3]).query(x[:,:3])
   p+=sum(x[(ds<=.65)&((x[:,3:5]*y[q,3:5]).sum(axis=1)>.99999),5])
  rows.append([i,total,p,100*p/total])
 v=np.array(rows);print(prefix,100*v[:,2].sum()/v[:,1].sum(),v[:,3].min(),v[:,3].argmin())
 if not prefix:
  with open('parallel.csv','w',newline='') as f:
   w=csv.writer(f);w.writerow(['ch','pair_mm','parallel_mm','pct']);w.writerows(np.round(v,5))
for ax,title in zip(axs,['F.Cu','In3.Cu','B.Cu']):
 ax.set(xlim=(0,75),ylim=(50,0),aspect='equal',title=title)
 ax.grid(alpha=.15)
fig.suptitle('SG32   /   LVDS routes only    + blue    - orange    /   top view, mm')
fig.savefig('pairs.png',dpi=180)
