import json,math
from pathlib import Path
from shapely import Point,Polygon,LineString,box,STRtree
tracks,pads,vias=json.load(open('sg32.json'))
obs=[];meta=[]
def add(p,n,w,l):
 obs.append(p);meta.append((n,w,l))
for n,r,s,g in pads:add(Polygon(g),n,0,'pad')
for n,l,a,c,w in tracks:add(LineString([a,c]),n,w/2,l)
for n,q,w,h in vias:add(Point(q),n,w,'via')
for x in (4,71):
 for y in (4,46):add(Point(x,y),'mount',2.85,'pad')
for rings in json.load(open('preview.json')):
 pts=[[(-x-100,-y-60) for x,y in r] for r in rings]
 add(Polygon(pts[0],pts[1:]),'ink',0,'ink')
tree=STRtree(obs)
out=[];new=[]
for n,r,s,g in sorted(pads,key=lambda item:(not item[1].startswith(('D1.','U1.')),item[1])):
 if n!='/GND' or not s or r.startswith('J2.'):continue
 p=Polygon(g);a=tuple(round(z,6) for z in p.centroid.coords[0])
 near=[(obs[i],*meta[i]) for i in tree.query(p.buffer(3))]
 if any(m==n and l=='F.Cu' and p.intersects(o) for o,m,w,l in near):continue
 found=False
 for d in ([.5] if r.startswith('U1.') else [i/20 for i in range(13,38)]):
  for dx,dy in ([(1,1),(-1,-1),(-1,1),(1,-1)] if r.startswith('U1.') else [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(-1,1),(1,-1)]):
   c=(round(a[0]+d*dx,6),round(a[1]+d*dy,6))
   if not (.8<c[0]<74.2 and .8<c[1]<49.2) or math.dist(a,c)>1.85:continue
   v=Point(c);line=LineString([a,c])
   if any(v.distance(o)<w+(.46 if l=='pad' else .33 if l=='ink' else .56 if l=='via' else .47) for o,m,w,l in near):continue
   if any(line.distance(o)<w+.31 for o,m,w,l in near if m!=n and l in ('pad','F.Cu','via')):continue
   if any(v.distance(q)<.82 or v.distance(seg)<.51 or line.distance(q)<.51 or seg.distance(line)<.37 for q,seg in new):continue
   out.append([a,c,.19]);new.append((v,line));found=True;break
  if found:break
 if not found:print('defer',r,a)
Path('stitch.json').write_text(json.dumps(out,indent=1)+'\n')
print(len(out))
