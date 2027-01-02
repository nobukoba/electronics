import sys,json,pcbnew as k
sys.path.insert(0,'../filter')
from reroute import xy,pos
b=k.LoadBoard('sg32.kicad_pcb')
g=json.load(open('geometry.json'))
change={(n,l,*a,*c):(u,v,w) for n,l,a,c,u,v,w in json.load(open('changes.json'))}
new={}
for t in b.GetTracks():
 if isinstance(t,k.PCB_VIA):continue
 n=t.GetNetname();l=b.GetLayerName(t.GetLayer())
 a=xy(t.GetStart());c=xy(t.GetEnd())
 key=n,l,*a,*c
 if key not in change:continue
 u,v,w=change.pop(key)
 t.SetStart(pos(u));t.SetEnd(pos(v));t.SetWidth(round(w*1e6))
 new[n,l,*a]=u;new[n,l,*c]=v
assert not change
for n,pts in g.items():
 for p in pts:p[:2]=new.get((n,['F.Cu','In3.Cu','B.Cu'][p[2]],*p[:2]),p[:2])
json.dump(g,open('geometry.json','w'),indent=1)
k.SaveBoard('sg32.kicad_pcb',b)
