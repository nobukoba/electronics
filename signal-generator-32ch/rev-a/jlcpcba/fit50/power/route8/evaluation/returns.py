import pcbnew as k,math,csv,json
b=k.LoadBoard('../sg32.kicad_pcb')
planes={b.GetLayerName(z.GetLayer()):z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND'}
refs={'F.Cu':'In1.Cu','In3.Cu':'In2.Cu','B.Cu':'In4.Cu'}
g=json.load(open('geometry.json'))
def xy(p):return (p.x/1e6-100,p.y/1e6-60)
ground=[xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA) and t.GetNetname()=='/GND']
pth=ground+[xy(p.GetPosition()) for p in b.GetPads() if p.GetNetname()=='/GND' and p.GetAttribute()==k.PAD_ATTRIB_PTH]
rows=[]
for net,path in sorted(g.items()):
 holes=[a[:2] for a,c in zip(path,path[1:]) if a[2]!=c[2]]
 nearest=max((min(math.dist(p,h) for h in ground) for p in holes),default=0)
 nearpth=max((min(math.dist(p,h) for h in pth) for p in holes),default=0)
 total=opened=outside=0
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA) or t.GetNetname()!=net:continue
  a,c=xy(t.GetStart()),xy(t.GetEnd())
  d=math.dist(a,c)
  total+=d
  count=math.ceil(d/.025)
  for i in range(count):
   q=tuple(u+(v-u)*(i+.5)/count for u,v in zip(a,c))
   p=k.VECTOR2I(round((q[0]+100)*1e6),round((q[1]+60)*1e6))
   if not planes[refs[b.GetLayerName(t.GetLayer())]].Contains(p):
    opened+=d/count
    if min(math.dist(q,h) for h in holes+[path[-1][:2]])>.85:outside+=d/count
 rows.append([net,len(holes),*[round(x,4) for x in (nearest,nearpth,total,opened,outside)]])
with open('returns.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['net','via_count','max_nearest_GND_via_mm','max_nearest_GND_via_or_PTH_mm','xy_mm','off_zone_mm','off_zone_beyond_0.85mm_mm']);w.writerows(rows)
print(len(rows),sum(r[1] for r in rows),max(rows,key=lambda r:r[2]), max(rows,key=lambda r:r[-1]),sum(r[-1]>0 for r in rows))
