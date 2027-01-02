"""Validate the actual Q20 manufacturing data, not just nominal KiCad values."""
import csv, math, os, zipfile, hashlib
from pathlib import Path
from gerbonara import GerberFile, ExcellonFile
from gerbonara.graphic_objects import Flash,Line
from shapely import box,Point
os.chdir(Path(__file__).resolve().parent)
def rows(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
bom=rows('BOM-without-J1.csv')
refs={r:l['LCSC Part #'] for l in bom for r in l['Designator'].split(',')}
pos={a['Ref']:a for a in rows('positions.csv')}
cpl=rows('CPL-Q20.csv')
assert len(bom)==len(set(refs.values()))==38 and len(refs)==len(cpl)==133
assert set(refs)=={r['Designator'] for r in cpl}==set(pos)-{'J1'}
off={'J2':(0,-1.30),'J3':(-2.35,-3.5)}
turn={r:-90 for r in 'D1 U3 U4 U5 U6 U7 U8 U9 U11'.split()}
turn['U10']=180
with open('checked.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['Ref','JLCPCB','X_mm','Y_mm','KiCad_deg','CPL_deg','DX','DY','status'])
 for c in cpl:
  r=c['Designator'];a=pos[r]
  dx,dy=off.get(r,(0,0))
  x=float(a['PosX'])-100+dx;y=float(a['PosY'])+132+dy
  rot=float(a['Rot'])%360
  assert abs(x-float(c['Mid X']))<.00001 and abs(y-float(c['Mid Y']))<.00001,r
  assert (rot+turn.get(r,0))%360==float(c['Rotation'])%360 and a['Side']==c['Layer'].lower()=='top',r
  w.writerow([r,refs[r],round(x,4),round(y,4),rot,c['Rotation'],dx,dy,'coordinate transform OK'])
print('38 ordering codes, 133 top-side transforms pass. J1 excluded.')
def audit(path):
 z=zipfile.ZipFile(path)
 def read(ext):
  name,=[k for k in z.namelist() if k.endswith(ext)]
  return (ExcellonFile if ext.endswith('drl') else GerberFile).from_string(z.read(name).decode()).objects
 drills=read('PTH.drl')
 vias=[Point(o.x,o.y) for o in drills if isinstance(o,Flash) and o.aperture.diameter==.2]
 def flashes(ext):
  return {(round(o.x,5),round(o.y,5)):o for o in read(ext) if isinstance(o,Flash)}
 cu=flashes('gtl'); mask=flashes('gts')
 for i in range(14):
  for j in range(14):
   xy=38.5+i,32.5+j
   assert cu[xy].aperture.diameter==.40 and mask[xy].aperture.diameter==.50
 print(path,'U1 196/196 Cu 0.40 mask 0.50 pitch 1.00')
 def rect(o):
  a,b=o.bounding_box()
  return box(*a,*b)
 near=[(round(min(rect(mask[k]).distance(p) for k in [(3.5,57.95),(6.2,57.95)])-.1,4),p.x,p.y) for p in vias]
 print('nearest L4 drill to exposed pad, conservative box',sorted(near)[:3])
 slots=sorted((round((o.x1+o.x2)/2,4),round((o.y1+o.y2)/2,4)) for o in drills if isinstance(o,Line))
 print('slot centers',slots)
 assert slots==sorted([(x,y) for x in [25.18,33.82] for y in [65.22,69.4]]+[(12.5,61.3),(12.5,67.3),(7.8,64.3)])
 violations=[]
 for p in vias:
  for k,m in mask.items():
   if abs(k[0]-p.x)<3 and abs(k[1]-p.y)<3 and rect(m).distance(p)<.1:violations.append((p.x,p.y,k))
 print('possible top mask vs drill overlaps',violations)
 if '20.zip' in path:assert min(near)[0]>=.25 and not violations
audit('../SG32-RevA-QUOTE-19.zip')
audit('SG32-RevA-QUOTE-20.zip')
