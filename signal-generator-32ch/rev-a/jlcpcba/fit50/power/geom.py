import json,pcbnew as k
b=k.LoadBoard('sg32.kicad_pcb')
def xy(p):return (p.x/1e6-100,p.y/1e6-60)
polys={}
for f in b.GetFootprints():
 c=f.GetCourtyard(k.F_CrtYd)
 polys[f.GetReference()]=[[xy(p.CPoint(i)) for i in range(p.PointCount())] for p in (c.Outline(j) for j in range(c.OutlineCount()))]
lines=[(t.GetNetname(),xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/1e6) for t in b.GetTracks() if not isinstance(t,k.PCB_VIA)]
json.dump((polys,lines),open('geometry.json','w'))
