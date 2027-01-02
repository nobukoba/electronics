import FreeCAD as F,Part,json
from pathlib import Path
v=F.Vector
s=Part.read('SG32-R13-review.step')
def probe(p):
 b=p.BoundBox
 return b.ZMin,b.ZMax,b.XLength,b.YLength
parts={}
for p in s.Solids:
 a,b,w,d=probe(p)
 if w>74:parts['pcb' if b-a<2 else ('base' if a<1 else 'lid')]=p
 if abs(p.BoundBox.Center.x-6.5)<.01 and abs(p.BoundBox.Center.y-6.5)<.01:
  parts['screw' if b-a>20 else 'nut']=p
print({k:probe(p) for k,p in parts.items()})
assert len(parts)==5
data={}
for k,p in parts.items():
 data[k]=[[[round(a.y-6.5,5),round(a.z,5)] for a in w.discretize(Deflection=.005)] for w in p.slice(v(1,0,0),6.5)]
Path('axis.json').write_text(json.dumps(data))
for x in [6.5,73.5]:
 for y in [6.5,48.5]:
  def cyl(r,z,h):return Part.makeCylinder(r,h,v(x,y,z))
  seat=cyl(2.65,6.9,1.8)
  for obj in ['base','lid']:
   assert abs(parts[obj].common(seat).Volume)<1e-7
  assert abs(parts['lid'].common(cyl(1.6,31,20)).Volume)<1e-7
  assert abs(parts['base'].common(cyl(2.025,-6,10.2)).Volume)<1e-7
  print(x,y,'seats, driver and nut access OK')
