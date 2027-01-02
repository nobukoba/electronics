import pcbnew as k,csv,math
from pathlib import Path
def layout(path):
 b=k.LoadBoard(str(Path(path).resolve()))
 return {f.GetReference():(round(k.ToMM(f.GetPosition().x)-100,6),round(k.ToMM(f.GetPosition().y)-60,6),f.GetOrientationDegrees(),f.GetValue()) for f in b.GetFootprints()}
def cpl(path):
 with open(path,encoding='utf-8-sig') as f:
  rows=list(csv.reader(f))[1:]
  assert len(rows)==135 and all(r[3]=='Top' for r in rows)
  return {r[0]:(float(r[1]),float(r[2]),float(r[4])) for r in rows}
a,b=layout('../q27/sg32.kicad_pcb'),layout('sg32.kicad_pcb')
u,v=cpl('../q27/CPL-Q27.csv'),cpl('CPL-Q30.csv')
assert a.keys()==b.keys() and u.keys()==v.keys() and len(v)==135 and 'J1' not in v
assert all(a[r][3]==b[r][3] for r in a)
for r in sorted(v):
 x,y,t,_=a[r];X,Y,T,_=b[r]
 assert abs((X-x)-(v[r][0]-u[r][0]))<1e-5 and abs((y-Y-5.4)-(v[r][1]-u[r][1]))<1e-5,r
 assert (T-t-v[r][2]+u[r][2])%360==0,r
 if a[r]!=b[r]:print(r,*v[r])
print('PASS 135 placements vs Q27, original centroid offsets retained')
for r in ('J1','H1','H2','H3','H4'):print(r,*b[r][:3])

