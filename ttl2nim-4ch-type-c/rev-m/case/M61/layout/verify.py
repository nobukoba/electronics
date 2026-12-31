import csv
from pathlib import Path
import pcbnew as k,os
root=Path(os.environ['REV'])
b=k.LoadBoard('M61-layout-draft.kicad_pcb')
pins={}
with open('positions.csv','w',newline='') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow('ref value X_mm Y_mm rotation_deg'.split())
 for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
  r=f.GetReference()
  x,y=f.GetPosition().x/1e6-87.125,f.GetPosition().y/1e6-46.5
  w.writerow([r,f.GetValue(),round(x,5),round(y,5),f.GetOrientationDegrees()])
  if r.startswith('H'):continue
  for p in f.Pads():
   n=str(p.GetNetname())
   assert pins.setdefault((r,str(p.GetNumber())),n)==n
expected={(row['Reference'],row['Pin']):row['Net'] for row in csv.DictReader(open(root/'MGR-LN/schematics/connections.csv'))}
assert pins==expected,(set(pins.items())^set(expected.items()))
print(len(pins),'unique pin assignments',len(set(pins.values())),'nets')
with open('lengths.csv','w',newline='') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow('net MGR_LN_mm M61A_mm difference_mm'.split())
 old=k.LoadBoard(str(root/'MGR-LN/pcb/ttl2nim-mgr.kicad_pcb'))
 for j in range(4):
  for name in ('IN','LP','Q','SUM','DRV','NIM'):
   net=name+str(j+1)
   l,m=[sum(t.GetLength()/1e6 for t in board.GetTracks() if t.GetNetname()==net) for board in [old,b]]
   print(net,round(l,3),round(m,3),round(m-l,3))
   w.writerow([net,round(l,5),round(m,5),round(m-l,5)])
