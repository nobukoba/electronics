import csv,json,shapely as sh
from shapely.affinity import translate
pads=[(r.split('-')[0],r,sh.Polygon(p)) for r,n,x,y,p,h in json.load(open('pads.json'))]
lemo={'J'+str(i) for i in range(1,9)}
vias=[(f'{n}@{x},{y}',sh.Point(x,y).buffer(w/2)) for n,x,y,u,v,w,l in json.load(open('layout.json'))['lines'] if (x,y)==(u,v)]
with open('local.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('ref dx_mm dy_mm lemo_mm nearest refpad_mm pad via_mm via'.split())
 for ref in ['C8','TP12','U1','TP2','R6','TP14']:
  for dx,dy in [(0,0),(0,-.05),(0,-.1),(0,-.15),(.1,0),(-.1,0),(.1,-.1),(-.1,-.1)]:
   q=translate(sh.union_all([p for k,r,p in pads if k==ref]),dx,dy)
   row=[ref,dx,dy]
   for items in [[(r,p) for k,r,p in pads if k in lemo],[(r,p) for k,r,p in pads if k!=ref and k not in lemo],vias]:
    g,r=min((q.distance(p),r) for r,p in items);row.extend([round(g,5),r])
   w.writerow(row)
