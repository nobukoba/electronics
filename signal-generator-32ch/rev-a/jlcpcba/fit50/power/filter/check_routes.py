import sys,json,math
from collections import defaultdict
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from itertools import combinations
from pathlib import Path
for file in sys.argv[1:]:
 tracks,pads,vias=json.loads(Path(file).read_text())
 pads=[(n,r,s,Polygon(g)) for n,r,s,g in pads]
 vias=[(n,Point(a),w,h) for n,a,w,h in vias]
 print(file,len(tracks),'segments',len(vias),'vias')
 for same in [True,False]:
  print('via-SMD same' if same else 'via-SMD different',min((round(v.distance(p)-w,6),r) for n,v,w,h in vias for m,r,s,p in pads if s and (n==m)==same))
 grouped=defaultdict(list);length=defaultdict(lambda:[0,0,0])
 illegal=0;invalid=0
 for n,l,a,c,w in tracks:
  x,y=[abs(round((i-j)*1e6)) for i,j in zip(a,c)]
  if x and y and x!=y:illegal+=1
  grouped[n,l].append((LineString([a,c]),w))
 print('illegal angles',illegal)
 for (n,l),lines in sorted(grouped.items()):
  ps=[p for m,r,s,p in pads if n==m and (not s or l=='F.Cu')]
  vs=[v for m,v,w,h in vias if n==m]
  inside=unary_union(ps)
  ls=[a for a,w in lines]
  g=unary_union(ls)
  length[n][0]+=sum(a.length for a in ls)
  length[n][1]+=g.difference(inside).length
  length[n][2]+=sum(a.difference(inside).length/w for a,w in lines)
  if sum(a.length for a in ls)-g.length>1e-6:invalid+=1;print('overlap',n,l)
  ends=defaultdict(int)
  for a in getattr(g,'geoms',[g]):
   for q in [a.coords[0],a.coords[-1]]:ends[q]+=1
  for q,d in ends.items():
   pt=Point(q)
   where='pad' if inside.covers(pt) else 'via' if any(pt.distance(v)<1e-6 for v in vs) else 'free'
   if d>=3 or (d==1 and where=='free'): invalid+=1;print(n,l,q,d,where)
  for (a,w),(c,u) in combinations(lines,2):
   if 0<a.distance(c)<(w+u)/2 and not set(a.coords)&set(c.coords) and not any(a.distance(p)==0 and c.distance(p)==0 for p in ps):
    print('near',n,l,list(a.coords),list(c.coords))
 for n in ['/1V0','/1V8','/2V5']:
  sense=sum(math.dist(a,c) for net,l,a,c,w in tracks if net==n and w==.2)
  print(n,'sense',round(sense,4))
 if Path(file).name=='sg32.json':
  assert not invalid and not illegal
  assert min(v.distance(p)-w for n,v,w,h in vias for m,r,s,p in pads if s)>.1
  assert all((w,h)==(.255,.15) for n,v,w,h in vias)
 print('net total_mm outside_mm outside_squares')
 for n in sorted(length):print(n,*[round(u,3) for u in length[n]])
 print('sum',*[round(sum(v),3) for v in zip(*length.values())])
 for n in ['/1V0','/1V8','/2V5']:
  # Sum the wide runs only, excluding low-current sense conductors and pad copper.
  for l in ['In3.Cu','B.Cu']:
   runs=[(g,w) for g,w in grouped[n,l] if w>=.65]
   if runs:print('wide',n,l,'mm, squares',round(sum(g.length for g,w in runs),3),round(sum(g.length/w for g,w in runs),3))
 smd=[(n,r,p) for n,r,s,p in pads if s]
 print('SMD different-net min',min((round(p.distance(q),5),r,t) for (n,r,p),(m,t,q) in combinations(smd,2) if n!=m))
 print('min trace width',min(w for n,l,a,c,w in tracks))
 print('min via drill spacing',round(min(a.distance(b)-h-j for (_,a,w,h),(_,b,u,j) in combinations(vias,2)),5))
 print('J1 vs SMD',min((round(p.distance(q),5),r,t) for n,r,s,p in pads if r.startswith('J1.') for m,t,q in smd))
