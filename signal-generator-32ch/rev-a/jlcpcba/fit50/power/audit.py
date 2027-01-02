import pcbnew as k,math,heapq,collections
from pathlib import Path
for filename in ('../../q30/sg32.kicad_pcb','sg32.kicad_pcb'):
 b=k.LoadBoard(filename)
 print(filename)
 def pt(p):return (p.x/1e6,p.y/1e6)
 def path(net,src,tgt):
  graph=collections.defaultdict(list)
  def edge(i,j,l):
   graph[i].append((l,j));graph[j].append((l,i))
  S=[];D=[]
  for f in b.GetFootprints():
   for pad in f.Pads():
    if pad.GetNetname()!=net:continue
    r=f.GetReference()
    size=pad.GetSize()
    D.append((r,pt(pad.GetPosition()),pad))
  for t in b.GetTracks():
   if t.GetNetname()!=net:continue
   if isinstance(t,k.PCB_VIA):S.append((pt(t.GetPosition()),pt(t.GetPosition()),-1,.255))
   else:S.append((pt(t.GetStart()),pt(t.GetEnd()),t.GetLayer(),t.GetWidth()/2e6))
  def proj(p,s):
   a,c,_,_=s;x,y=a;u,v=c[0]-x,c[1]-y;h=max(0,min(1,((p[0]-x)*u+(p[1]-y)*v)/max(1e-20,u*u+v*v)))
   return (x+u*h,y+v*h)
  split=[{a,c} for a,c,_,_ in S]
  for i,s in enumerate(S):
   a,c,l,w=s
   for j,(A,C,L,W) in enumerate(S):
    if j==i or (l!=L and min(l,L)>=0):continue
    for p in (A,C):
     q=proj(p,s)
     if math.dist(q,p)<=w+W+1e-6:
      split[i].add(q);edge((i,q),(j,p),math.dist(q,p))
   if l==k.F_Cu:
    for r,p,pad in D:
     q=proj(p,s)
     if pad.HitTest(k.VECTOR2I(round(q[0]*1e6),round(q[1]*1e6))):
      split[i].add(q);edge((i,q),(r,p),math.dist(q,p))
  for i,pts in enumerate(split):
   t=sorted(pts)
   for u,v in zip(t,t[1:]):edge((i,u),(i,v),math.dist(u,v))
  queue=[(0,0,(r,p)) for r,p,_ in D if r==src];seen=set();counter=0
  while queue:
   d,_,u=heapq.heappop(queue)
   if u in seen:continue
   seen.add(u)
   if u[0]==tgt:return round(d,3)
   for length,v in graph[u]:
    counter+=1;heapq.heappush(queue,(d+length,counter,v))
 for c,n,l in [('C59','/1V0','L1'),('C60','/1V0','L1'),('C61','/1V8','L2'),('C62','/2V5','L3')]:
  print(c,'U1',path(n,c,'U1'),l,path(n,c,l))
 zones=[z for z in b.Zones() if z.GetNetname()=='/GND']
 vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
 ground=[t for t in vias if t.GetNetname()=='/GND']
 print(len(vias),'vias',len(ground),'GND',len(zones),'planes')
 assert len(zones)==3 and all(z.GetFilledPolysList(z.GetLayer()).Contains(v.GetPosition()) for v in ground for z in zones)
 assert all(v.GetDrillValue()==300000 and v.GetWidth(k.F_Cu)==510000 for v in vias)
