import json,re,zipfile
from gerbonara import GerberFile
from pathlib import Path
from shapely import Polygon,Point
import csv
tracks,pads,vias=json.load(open('sg32.json'))
z=zipfile.ZipFile('SG32-FIT50-ROUTE7B-DFM-ONLY.zip')
s=z.read('sg32-PTH.drl').decode().replace('\r','')
assert 'T1C0.300\n' in s
def point(x,y):return round(float(x),4),round(float(y),4)
drills={point(x,y) for x,y in re.findall(r'X([.\d]+)Y([.\d]+)',s.split('\nT1\n')[1].split('\nT')[0])}
holes={point(x,50-y) for n,(x,y),*_ in vias}
assert len(drills)==len(holes)==len(vias)==491
assert all(sum(max(abs(x-u),abs(y-v))<.00056 for u,v in drills)==1 for x,y in holes)
for name in z.namelist()[:6]:
 g=GerberFile.from_string(z.read(name).decode())
 v={point(a.x,a.y) for a in g.objects if type(a).__name__=='Flash' and getattr(a.aperture,'diameter',None)==.51}
 print(name,len(v&holes))
 assert v>=holes
geom=json.load(open('../route4/geometry.json'))
assert len(geom)==64
with open('endpoints.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('net source source_x source_y connector connector_x connector_y'.split())
 for n,p in sorted(geom.items()):
  pp=[(r,Polygon(g)) for m,r,b,g in pads if m==n]
  (r,a),=[q for q in pp if q[0].startswith('U1.')]
  (s,b),=[q for q in pp if q[0].startswith('J1.')]
  assert len(pp)==2 and a.contains(Point(p[0][:2])) and b.contains(Point(p[-1][:2]))
  assert int(s.split('.')[1])==5+2*int(n[3:5])+(n[-1]=='N')
  w.writerow([n,r,*p[0][:2],s,*p[-1][:2]])
print('64 polarity / connector endpoint checks')
