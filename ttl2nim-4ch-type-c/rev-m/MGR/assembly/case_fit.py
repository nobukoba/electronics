import FreeCAD as App, Part
from pathlib import Path
import csv,sys
folder=Path(sys.argv[1])
rows=[]
for part in ['base','lid']:
 model=Part.read(str(folder/(part+'.step')))
 print(model.BoundBox)
 for r in csv.DictReader(open('MGR/assembly/CPL-MGR-DRAFT.csv')):
  ref=r['Designator']
  if ref not in 'C5 C8 C9 C10 R10 R50 R51 U2 D1 R2 R5 R9 R6 R1 R15 R25 R35 R45 D2 D3 D4 D5 D6 D7 D8 D9 D10 D11 D12'.split():continue
  x=float(r['Mid X'])-.7
  y=float(r['Mid Y'])-3
  w,d,h=(4.1,3.55,1.7) if ref=='U2' else (4.55,2.25,1.3) if ref=='D1' else (1.3,.9,.65) if ref.startswith('D') else (3,1.5,1.2)
  if float(r['Rotation'])%180:w,d=d,w
  box=Part.makeBox(w,d,h,App.Vector(x-w/2,y-d/2,7.1))
  gap=box.distToShape(model)[0]
  rows.append([part,ref,round(x,3),round(y,3),w,d,h,round(gap,4)])
  assert gap>0,(part,ref,gap)
print(min(r[-1] for r in rows))
with open('MGR/assembly/MG57-clearance.csv','w',newline='') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('part ref x y width depth height gap_mm'.split())
 out.writerows(rows)
