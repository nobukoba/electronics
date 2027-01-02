"""KiCad 10 Python. Compare two placement alternatives without changing the PCB."""
import json,math,statistics
from pathlib import Path
import pcbnew as k
def xy(n):
 p=b.FindFootprintByReference(n).GetPosition()
 return round(p.x/1e6-100,4),round(p.y/1e6-60,4)
def plan(dx):
 mv={n:(xy(n)[0]+dx,xy(n)[1]) for n in ['U1','C59','C60','C61','C63','U3','C6','R6','Y1','C7']+['C'+str(i) for i in range(14,34)]}
 mv.update(TP7=(70,31),TP8=(70,28),TP9=(73,28),TP10=(73,31),TP11=(73,34),R12=(68.6,26),R14=(69,33.8),R15=(69,35.6),R13=(67,31.6),R11=(70.3,15.1),R18=(71.6,13.6),R34=(71.6,11.8),R17=(69.3,18.55),R10=(58.49,10.25),TP4=(73,17.5),TP5=(73,37),R7=(47,13))
 if dx==0:
  mv={n:t for n,t in mv.items() if n in ['TP7','TP8','TP9','TP10','TP11','R12','R14','R15']}
 else:
  mv.update(R9=(53.2,9.72),R35=(72.7,9.5),TP3=(72.7,7.5),TP2=(69.9,9.9))
 mv.update(H2=(71,4),C71=(4,7.45))
 return mv
for dx in [0,4]:
 shift=json.load(open('shift-osc.json'))
 b=k.LoadBoard('../q30/sg32.kicad_pcb')
 for n,(x,y) in shift.items():
  f=b.FindFootprintByReference(n)
  f.SetPosition(f.GetPosition()+k.VECTOR2I(round(x*1e6),round(y*1e6)))
 for n,(x,y) in plan(dx).items():
  a,c=xy(n);shift[n]=[round(shift[n][0]+x-a,5),round(shift[n][1]+y-c,5)]
 name='right'+str(dx)
 json.dump(shift,open('shift-'+name+'.json','w'))
 exec(Path('check.py').read_text().replace('shift50.json','shift-'+name+'.json').replace('courtyards.json','courtyards-'+name+'.json'))
 for num in range(1,5):
  hole='H'+str(num)
  assert xy(hole)==[(4,4),(71,4),(71,46),(4,46)][num-1]
  assert not any(g[hole].Collide(g[m],220000) for m in g if m!=hole)
  print(hole,xy(hole),[m for m in g if m!=hole and g[hole].Collide(g[m],220000)])
 for ref,shape in g.items():
  if ref not in ('J1','J2','J3'):
   a=shape.BBox()
   assert a.GetX()>=100000000 and a.GetY()>=60000000 and a.GetRight()<=175000000 and a.GetBottom()<=110000000,ref
 def ends(n,net):
  return [(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in b.FindFootprintByReference(n).Pads() if p.GetNetname()==net]
 def distance(a,c,net):
  return min(math.dist(u,v) for u in ends(a,net) for v in ends(c,net))
 lengths={p.GetNetname():distance('U1','J1',p.GetNetname()) for p in b.FindFootprintByReference('U1').Pads() if p.GetNetname().startswith('/CH')}
 assert len(lengths)==64
 print(name,'clock',round(distance('Y1','R6','/OSC')+distance('R6','U1','/ref125'),3),'C7',round(distance('Y1','C7','/2V5'),3),'mean',round(statistics.mean(lengths.values()),3),'max',round(max(lengths.values()),3),max(lengths,key=lengths.get))
 print('x gap U1 U2', (g['U1'].BBox().GetX()-g['U2'].BBox().GetRight())/1e6)
