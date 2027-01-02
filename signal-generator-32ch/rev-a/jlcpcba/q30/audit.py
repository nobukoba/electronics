"""Validate the actual Q30 manufacturing data, not just nominal KiCad values."""
import csv, math, os, zipfile, hashlib
from pathlib import Path
from gerbonara import GerberFile, ExcellonFile
from gerbonara.graphic_objects import Flash,Line
from shapely import box,Point
os.chdir(Path(__file__).resolve().parent)
def audit(path):
 z=zipfile.ZipFile(path)
 def read(ext):
  name,=[k for k in z.namelist() if k.endswith(ext)]
  return (ExcellonFile if ext.endswith('drl') else GerberFile).from_string(z.read(name).decode()).objects
 drills=read('PTH.drl')
 vias=[Point(o.x,o.y) for o in drills if isinstance(o,Flash) and o.aperture.diameter==.30]
 def flashes(ext):
  return {(round(o.x,5),round(o.y,5)):o for o in read(ext) if isinstance(o,Flash)}
 cu=flashes('gtl'); mask=flashes('gts')
 for i in range(14):
  for j in range(14):
   xy=38.5+i,round(20.1+j,2)
   assert cu[xy].aperture.diameter==.40 and mask[xy].aperture.diameter==.50
 print(path,'U1 196/196 Cu 0.40 mask 0.50 pitch 1.00')
 def rect(o):
  a,b=o.bounding_box()
  return box(*a,*b)
 near=[(round(min(rect(mask[k]).distance(p) for k in [(3.5,45.55),(6.2,45.55)])-.150,4),p.x,p.y) for p in vias]
 print('nearest L4 drill to exposed pad, conservative box',sorted(near)[:3])
 slots=sorted((round((o.x1+o.x2)/2,4),round((o.y1+o.y2)/2,4)) for o in drills if isinstance(o,Line))
 print('slot centers',slots)
 assert slots==sorted([(x,y) for x in [25.18,33.82] for y in [52.82,57.0]]+[(12.5,48.9),(12.5,54.9),(7.8,51.9)])
 from gerbonara.apertures import CircleAperture
 violations=[];gaps=[]
 for p in vias:
  for k,m in mask.items():
   if abs(k[0]-p.x)<3 and abs(k[1]-p.y)<3:
    distance=Point(*k).distance(p)-m.aperture.diameter/2 if isinstance(m.aperture,CircleAperture) else rect(m).distance(p)
    gaps.append((round(distance-.150,5),k))
    if distance<.150:violations.append((p.x,p.y,k))
 print('minimum drill to top mask clearance and TP2/3/5',min(gaps),[min(g for g in gaps if g[1]==k) for k in [(70.8368,49.6),(73.1736,49.6),(73.3,43.3)]])
 print('possible top mask vs drill overlaps',violations)
 assert not violations
 assert len(vias)==400
 for ext in ['gtl','g1','g2','g3','g4','gbl']:
  layer=flashes(ext)
  centers=[(x,y) for (x,y),o in layer.items() if getattr(o.aperture,'diameter',None)==.51]
  matches=[[(x,y) for x,y in centers if abs(x-p.x)<=.000501 and abs(y-p.y)<=.000501] for p in vias]
  assert all(len(m)==1 for m in matches) and len({m[0] for m in matches})==400,ext
 print('400 plated vias, 0.30 drill / 0.51 copper verified on six layers')

audit('SG32-RevA-QUOTE-30.zip')



