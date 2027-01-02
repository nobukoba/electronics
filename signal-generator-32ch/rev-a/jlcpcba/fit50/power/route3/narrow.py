import math,json
import numpy as np
from scipy.spatial import cKDTree
from pathlib import Path
jobs=json.loads(Path('jobs.json').read_text())
paths=[list(map(int,l.split()[1:])) for l in Path('paths.txt').read_text().splitlines()]
L=751*501
for (_,_,a,b),p in zip(jobs,paths):
 if p and [p[0]%751,p[0]%L//751]!=a[:2]:p.reverse()
# Only compress dense intervals where a 0.15 mm trace cannot pass
points=[(p%751,p%L//751,p//L*10,i,k) for i,a in enumerate(paths) for k,p in enumerate(a)]
narrow=set()
for a,b in cKDTree(np.array(points)[:,:3]).query_pairs(2.8):
 x,y,z,i,k=points[a];u,v,w,j,h=points[b]
 if i==j or jobs[i][0]==jobs[j][0]:continue
 for t,r in [(i,k),(j,h)]:
  for m in range(r-2,r+2):narrow.add((t,m))
print(len(narrow))
Path('narrow.json').write_text(json.dumps(sorted(narrow)))



# Tight segments at vias or pre-existing copper. Use exact geometry near each grid point.
from shapely import Point,LineString,Polygon,STRtree
tracks,pads,vias=json.loads(Path('../dfm1/sg32.json').read_text())
items=[]
for n,a,r,h in vias:
 if a==[29.5,10.6266]:a=[29.1,10.6]
 items.append((n,3,Point(a),.38))
for i,p in enumerate(paths):
 for a,b in zip(p,p[1:]):
  if a//L!=b//L:items.append((jobs[i][0],3,Point(a%751/10,a%L//751/10),.38))
for n,r,s,g in pads:items.append((n,0 if s else 3,Polygon(g),.10 if n else .25))
for n,l,a,b,w in tracks:items.append((n,['F.Cu','In3.Cu','B.Cu'].index(l),LineString([a,b]),w/2+.10))
tree=STRtree([a[2] for a in items])
for i,p in enumerate(paths):
 for k,(a,b) in enumerate(zip(p,p[1:])):
  if a//L!=b//L:continue
  line=LineString([(q%751/10,q%L//751/10) for q in (a,b)])
  for j in tree.query(line,predicate='dwithin',distance=.6):
   n,z,g,d=items[j]
   if n==jobs[i][0] or z not in (3,a//L):continue
   if line.distance(g)<d+jobs[i][1]/2+.001:
    narrow.add((i,k));break
Path('narrow.json').write_text(json.dumps(sorted(narrow)))
