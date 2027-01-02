import csv,zipfile,re,json
from gerbonara import GerberFile
from matplotlib import pyplot as plt
from matplotlib.patches import Circle,Rectangle
from shapely.geometry import LineString,Point,box
import hashlib
for name in ['BOM-without-J1.csv','CPL-FIT50.csv','SG32-FIT50-ROUTE8B-DFM-ONLY.zip']:
 print(name,hashlib.sha256(open(name,'rb').read()).hexdigest())
b,c=[list(csv.DictReader(open(f))) for f in ['BOM-without-J1.csv','CPL-FIT50.csv']]
a=[v for row in b for v in re.split(r'[, ]+',row['Designator']) if v]
p=[row['Designator'] for row in c]
assert len(set(a))==len(a)==len(set(p))==len(p)==136 and set(a)==set(p) and 'J1' not in p and all(r['Layer']=='Top' for r in c)
assert [p for p in json.load(open('sg32.json'))[1] if p[1].startswith('J1.')]==json.load(open('j1.json'))
z=zipfile.ZipFile(name)
fig,axes=plt.subplots(1,2,figsize=(9,3.6),layout='constrained')
for ax,(x,y,title) in zip(axes,[(58.455,11,'J1   /   KEL pin 1'),(20.5,47.8,'J3   /   DC input')]):
 ax.set(xlim=(x-4,x+4),ylim=(y-2.65,y+2.65),aspect='equal',title=title,facecolor='#124b49')
 ax.tick_params(labelsize=7)
 for ext,col in [('gm1','#ff7272'),('gto','#ffffff'),('gts','#dcaa53')]:
  for obj in GerberFile.from_string(z.read(next(n for n in z.namelist() if n.endswith(ext))).decode()).objects:
   (u,v),(U,V)=obj.bounding_box()
   if U<x-4 or u>x+4 or V<y-2.65 or v>y+2.65:continue
   color=col if obj.polarity_dark else '#124b49'
   if type(obj).__name__=='Line':
    poly=LineString([(obj.x1,obj.y1),(obj.x2,obj.y2)]).buffer(obj.aperture.diameter/2)
    ax.fill(*poly.exterior.xy,color=color,lw=0)
   elif type(obj).__name__=='Flash':
    if hasattr(obj.aperture,'diameter'):ax.add_patch(Circle((obj.x,obj.y),obj.aperture.diameter/2,color=color,lw=0))
    else:ax.add_patch(Rectangle((u,v),U-u,V-v,color=color,lw=0))
 d=z.read('sg32-PTH.drl').decode().replace('\r','')
 tools=dict(re.findall(r'(T\d+)C([\d.]+)',d))
 for l in d.splitlines():
  if l in tools:dia=float(tools[l])
  if l.startswith('X') and 'G85' not in l:
   a,b=map(float,l[1:].split('Y'))
   if abs(x-a)<4.3 and abs(y-b)<3:ax.add_patch(Circle((a,b),dia/2,color='#082225',lw=0))
fig.savefig('legend.png',dpi=115)
