import zipfile,math,json
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from gerbonara import GerberFile
holes=[(4,4),(71,4),(4,46),(71,46)]
def read(z,ext):
 return GerberFile.from_string(z.read(next(n for n in z.namelist() if n.endswith(ext))).decode()).objects
def geometry(obs,x,y):
 shapes=[]
 for o in obs:
  (a,b),(u,v)=o.bounding_box()
  if x-4>u or x+4<a or y-4>v or y+4<b or not o.polarity_dark:continue
  if type(o).__name__=='Line':shapes.append(LineString([(o.x1,o.y1),(o.x2,o.y2)]).buffer(o.aperture.diameter/2))
  elif type(o).__name__=='Arc':shapes.append(unary_union([LineString([(l.x1,l.y1),(l.x2,l.y2)]).buffer(l.aperture.diameter/2) for l in o.approximate(max_error=.002)]))
  elif type(o).__name__=='Flash' and hasattr(o.aperture,'diameter'):shapes.append(Point(o.x,o.y).buffer(o.aperture.diameter/2))
  else:shapes.append(box(a,b,u,v))
 return unary_union(shapes)
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from pathlib import Path
from shapely import get_parts
from shapely.affinity import translate
fig,axes=plt.subplots(2,4,figsize=(10,5.2),layout='constrained')
for zi,path in enumerate(['SG32-ROUTE9-QUOTE.zip','SG32-FIT50-ROUTE9-DFM-ONLY.zip']):
 z=zipfile.ZipFile(path)
 for row,(face,ext,mask) in enumerate([('F','gto','gts'),('B','gbo','gbs')]):
  silk=read(z,ext);pads=read(z,mask)
  for col,(x,Y) in enumerate([holes[i] for i in [0,1,3,2]]):
   y=50-Y
   seg=[LineString([(a,50-b),(c,50-d)]) for side,u,w,(a,b),(c,d) in json.load(open('hex.json')) if (side,u,w)==(face,x,Y)]
   added=[];rest=[]
   for o in silk:
    if type(o).__name__=='Line' and abs(o.aperture.diameter-.16)<1e-6 and any(LineString([(o.x1,o.y1),(o.x2,o.y2)]).hausdorff_distance(l)<.00001 for l in seg):added.append(o)
    else:rest.append(o)
   assert len(added)==len(seg)
   ink=geometry(added,x,y); other=geometry(rest,x,y); pad=geometry(pads,x,y)
   clear=unary_union([(Point(o.x,o.y).buffer(o.aperture.diameter/2) if hasattr(o.aperture,"diameter") else box(*sum(o.bounding_box(),()))) for o in rest if not o.polarity_dark and type(o).__name__=='Flash' and abs(o.x-x)<5 and abs(o.y-y)<5])
   gaps=[ink.distance(Point(x,y)),ink.distance(box(0,0,75,50).boundary),ink.distance(pad),ink.distance(other) if not other.is_empty else 10,ink.distance(clear)]
   print(path,face,x,Y,*[round(g,4) for g in gaps])
   assert all(a>=b for a,b in zip(gaps,[2.69,.5,.2,.15,.001]))
   if zi:continue
   ax=axes[row,col]
   for shapes,color in [(pad,'#daa95e'),(other.difference(clear),'#fafafa'),(ink,'#fafafa')]:
    for g in get_parts(shapes):
     if g.geom_type=='Polygon':
      ax.fill(*g.exterior.xy,color=color,lw=0)
      for ring in g.interiors:ax.fill(*ring.xy,color='#105347',lw=0)
   ax.add_patch(Circle((x,y),1.1,color='#091d25'))
   ax.set(xlim=(x-4,x+4) if not row else (x+4,x-4),ylim=(y-4,y+4),xticks=[],yticks=[],aspect='equal',facecolor='#105347',title=f'{"Front" if not row else "Back"}   /   H{col+1}')
fig.savefig('spacers.png',dpi=120)
