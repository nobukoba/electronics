from pathlib import Path
import zipfile,gerbonara,sys,json,math
from shapely import Polygon,Point,STRtree,LineString,box
root=Path(sys.argv[1])
z=zipfile.ZipFile(next(root.glob('SG32-FIT50-ROUTE*B-DFM-ONLY.zip')) if root.name=='route7' else sorted(root.glob('SG32-FIT50-ROUTE8*-DFM-ONLY.zip'))[-1])
def get(ext):return gerbonara.GerberFile.from_string(z.read(next(i for i in z.namelist() if i.endswith(ext))).decode()).objects
tracks,pads,vias=json.loads((root/'sg32.json').read_text())
def padname(x,y):return min(pads2,key=lambda t:abs(t[0]-x)+abs(t[1]-y))[2]
pads2=[(*Polygon(pts).centroid.coords[0],ref) for n,ref,s,pts in pads]
def pos(x,y):return round(x,6),round(50-y,6)
def mask(f):
 (l,b),(r,t)=f.bounding_box()
 typ=type(f.aperture).__name__
 d=0
 if typ=='ApertureMacroInstance':d=max([getattr(p,'r',0) for p in f.to_primitives()])
 elif typ!='RectangleAperture':d=min(r-l,t-b)/2
 d=min(d,(r-l)/2-1e-8,(t-b)/2-1e-8)
 return box(l+d,50-t+d,r-d,50-b-d).buffer(d,48) if d else box(l,50-t,r,50-b)
fs=get('gts')
masks=[mask(f) for f in fs];tree=STRtree(masks)
refs=[padname(*pos(f.x,f.y)) for f in fs]
nets={(tuple(a),tuple(b)):n for n,l,a,b,w in tracks if l=='F.Cu'}
names={r:n for n,r,*_ in pads}
for layer,limit in [('gtl',.153),('gto',.1799)]:
 hits=[]
 for o in get(layer):
  if not o.polarity_dark:continue
  typ=type(o).__name__
  if typ=='Line':
   a=pos(o.x1,o.y1);b=pos(o.x2,o.y2)
   geom=LineString([a,b]);d=o.aperture.diameter/2
  elif layer=='gtl':continue
  elif typ=='Flash':
   a=b=pos(o.x,o.y);geom=Point(a);d=o.aperture.diameter/2
  elif typ=='Region':
   a=b=pos(*o.outline[0]);geom=Polygon([pos(*p) for p in o.outline]);d=0
  else:
   a=pos(o.x1,o.y1);b=pos(o.x2,o.y2)
   geom=LineString([pos(p.x1,p.y1) for p in o.approximate(max_error=.0005)]+[b]);d=o.aperture.diameter/2
  for i in tree.query(geom,predicate='dwithin',distance=d+limit):
   gap=geom.distance(masks[i])-d
   if layer=='gtl' and (gap<=0 or nets.get((a,b))==names[refs[i]]):continue
   hits.append((round(gap,5),refs[i],nets.get((a,b),'') if layer=='gtl' else typ,a,b,round(d*2,5)))
 print(layer,len(hits))
 for v in sorted(hits):print(*v)
