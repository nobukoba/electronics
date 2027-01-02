"""Lengths on front copper, and nearest SMD edge to J1 plated pads."""
from pathlib import Path
import json,math,re
for folder in ('../q29','.'):
 s=(Path(folder)/'sg32.kicad_pcb').read_text('utf8')
 pads=json.loads((Path(folder)/'pads.json').read_text())
 print(folder)
 for n in ('/SW1','/SW2','/SW3'):
  wires=[]
  for a in re.findall(r'(?ms)^\t\(segment\n.*?^\t\)$',s):
   if '(net "'+n+'")' in a:
    assert 'F.Cu' in a
    u,v=[(float(x),float(y)) for x,y in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)',a)]
    wires.append((math.dist(u,v),float(re.search(r'\(width ([\d.]+)',a)[1])))
  print(n,len(wires),'segments, mm',round(sum(w for w,t in wires),4),'widths',set(t for w,t in wires))
 gap=min((math.hypot(max(x-X2,x2-X,0),max(y-Y2,y2-Y,0)),r) for _,x,y,X,Y,_,r,th in pads if not th for _,x2,y2,X2,Y2,_,R,_ in pads if R=='J1')
 print('J1 vs SMD box mm',gap)
 assert gap[0]>=2.03
 for i in range(3):
  def center(r,n):
   x,y=max([((x+X)/2,(y+Y)/2) for net,x,y,X,Y,_,ref,_ in pads if r==ref and n==net],key=lambda p:p[1])
   return x,y
  print('U'+str(4+i),'VIN-Cin pad centers mm',round(math.dist(center('U'+str(4+i),'/EXT5'),center('C'+str(8+2*i),'/EXT5')),3))

