from pathlib import Path
import pcbnew as k,csv
b=k.LoadBoard(str(Path('sg32.kicad_pcb').resolve()))
with open('pin1.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['ref','pad','x_from_left_mm','y_from_top_mm','location','net'])
 for ref in ['U'+str(i) for i in range(1,12)]+['D1','Y1','Y2','J2','J3']:
  fp=b.FindFootprintByReference(ref)
  n={'U1':'A1','J2':'A1'}.get(ref,'1')
  pad=fp.FindPadByNumber(n); v=pad.GetPosition();d=v-fp.GetPosition()
  w.writerow([ref,n,round(v.x/1e6-100,5),round(v.y/1e6-60,5),('T' if d.y<0 else 'B')+('L' if d.x<0 else 'R' if d.x else 'C'),pad.GetNetname()])
