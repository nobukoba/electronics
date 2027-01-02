"""Check horizontal sections through exported STEP skins in FreeCAD Python."""
import FreeCAD as App,Part,json,math
from pathlib import Path
V=App.Vector
marks=[Part.makePolygon([V(x,y-5,29.6) for x,y in g[0]]) for g in json.loads(Path('marks.json').read_text())[0]]
for name,z,rad in [('lid',29.6,3.55),('base',1,3.55)]:
 for rev in [13]:
  root=Path('../R'+str(rev))
  s=Part.read(str(root/f'SG32-R{rev}-{name}.step'))
  assert s.isValid() and len(s.Solids)==1
  slots=[w for w in s.slice(V(0,0,1),z) if w.BoundBox.YLength>8 and w.BoundBox.XLength<4]
  total=sum(Part.Face(w).Area for w in slots)
  print(rev,name,len(slots),round(total,3),'mm2',round(total/44,2),'percent')
  if rev==11: continue
  assert len(slots)==(32 if name=='lid' else 24)
  assert all(abs(w.BoundBox.XLength-2.4)<1e-5 for w in slots)
  if name=='base':assert all(sum(abs(w.BoundBox.Center.y-y)<1e-5 for w in slots)==12 for y in (19,36))
  gaps={'web':min(a.distToShape(b)[0] for i,a in enumerate(slots) for b in slots[:i]),
        'boss':min(w.distToShape(Part.Vertex(V(x,y,z)))[0]-rad for x in (6.5,73.5) for y in (6.5,48.5) for w in slots),
        'wall':min(min(b.XMin-2,78-b.XMax,b.YMin-2,53-b.YMax) for b in [w.BoundBox for w in slots])}
  if name=='lid':gaps['engraving']=min(w.distToShape(m)[0] for w in slots for m in marks)
  print('clearances mm', {k:round(v,3) for k,v in gaps.items()})
  assert min(gaps.values())>=1.2
