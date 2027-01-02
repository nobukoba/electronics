import sys,math,csv,pcbnew as k
sys.path.insert(0,'../filter')
from reroute import xy
with open('openings.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['rev','net','layer','type','missing_mm'])
 for rev in ('route3','route4'):
  b=k.LoadBoard('../'+rev+'/sg32.kicad_pcb')
  planes={b.GetLayerName(z.GetLayer()):z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND'}
  refs={'F.Cu':'In1.Cu','In3.Cu':'In2.Cu','B.Cu':'In4.Cu'}
  holes=[xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
  pads=[xy(p.GetPosition()) for p in b.FindFootprintByReference('J1').Pads() if p.GetNumber()]
  totals={}
  for t in b.GetTracks():
   if isinstance(t,k.PCB_VIA) or not t.GetNetname().startswith('/CH'):continue
   a,c=xy(t.GetStart()),xy(t.GetEnd())
   l=math.dist(a,c);count=math.ceil(l/.025)
   layer=b.GetLayerName(t.GetLayer())
   for i in range(count):
    p=tuple(u+(v-u)*(i+.5)/count for u,v in zip(a,c))
    q=k.VECTOR2I(round((p[0]+100)*1e6),round((p[1]+60)*1e6))
    if planes[refs[layer]].Contains(q):continue
    group='J1' if min(math.dist(p,h) for h in pads)<.9 else 'via' if min(math.dist(p,h) for h in holes)<.55 else 'other'
    key=(t.GetNetname(),layer,group);totals[key]=totals.get(key,0)+l/count
  for key,v in sorted(totals.items()):w.writerow([rev,*key,round(v,6)])
  for name in ['J1','via','other']:print(rev,name,round(sum(v for k1,v in totals.items() if k1[-1]==name),3))
