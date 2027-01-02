import math,json,numpy as np
for folder in ['../route2/','']:
 g=json.load(open(folder+'geometry.json'))
 rows=[]
 for n,ps in g.items():
  for a,b,c in zip(ps,ps[1:],ps[2:]):
   if a[2]!=b[2] or b[2]!=c[2]:continue
   u=np.subtract(a,b);v=np.subtract(c,b)
   theta=round(math.degrees(math.acos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1))))
   if theta<135:rows.append((n,b,theta))
 print(folder,len(rows),rows[:12])
