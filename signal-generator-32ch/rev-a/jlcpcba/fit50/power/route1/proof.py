import sys
sys.path.insert(0,'../filter')
"""Crop of the back as seen in a mirror of the Gerber XY view."""
import tempfile,subprocess,json,re
from pathlib import Path
from gerbonara import GerberFile
from shapely.geometry import box,LineString,Polygon,Point
from shapely.ops import unary_union
with tempfile.TemporaryDirectory() as td:
 subprocess.run(['C:/Program Files/KiCad/10.0/bin/kicad-cli.exe','pcb','export','gerbers','--layers','B.Silkscreen','--subtract-soldermask','-o',td+'/','sg32.kicad_pcb'],check=True)
 g=GerberFile.open(next(Path(td).glob('*.gbo')))
 shapes=[];holes=[]
 for o in g.objects:
  if not o.polarity_dark:
   (x,y),(X,Y)=o.bounding_box()
   holes.append(box(x,y,X,Y))
  elif type(o).__name__=='Region':shapes.append(Polygon(o.outline).buffer(0))
  else:shapes.append(LineString([(o.x1,o.y1),(o.x2,o.y2)]).buffer(o.aperture.diameter/2))
 logo=sorted([p for p in shapes if isinstance(p,Polygon) and p.area>1],key=lambda p:-p.centroid.x)
 assert len(logo)==5
 assert sorted(len(p.interiors) for p in logo)==[0,0,1,1,6]
 for p in logo:
  for d in [-.08,.08]:
   q=p.buffer(d)
   assert not q.is_empty and q.geom_type=='Polygon' and len(q.interiors)==len(p.interiors)
 from shapely.affinity import scale,translate
 from silk_logo import official
 raw=scale(official(),.85,.85,origin=(0,0))
 expected=translate(scale(raw,-1,-1,origin=(0,0)),126.9,-81.65)
 actual=unary_union(logo)
 error=expected.boundary.hausdorff_distance(actual.boundary)
 print('official boundary error mm',error)
 assert error < .003
 assert expected.symmetric_difference(actual).area < .0001
 assert min(p.distance(q) for i,p in enumerate(logo) for q in logo[i+1:])>=.15
 def rings_of(g):
  return [[[list(pt) for pt in r.coords] for r in [p.exterior,*p.interiors]] for p in g.geoms]
 Path('comparison.json').write_text(json.dumps([rings_of(raw),rings_of(translate(scale(actual,-1,-1,origin=(0,0)),126.9,-81.65))]))
 print('ink area',sum(p.area for p in logo))
 print('gap',min(p.distance(q) for i,p in enumerate(logo) for q in logo[i+1:]))
 ink=unary_union(shapes)
 vias=[Point(float(x),-float(y)).buffer(.15) for x,y in re.findall(r'\(via\s+\(at ([\d.]+) ([\d.]+)',Path('sg32.kicad_pcb').read_text(encoding='utf8'))]
 print('min mask, via drill gap mm',ink.distance(unary_union(holes)),ink.distance(unary_union(vias)))
 assert min(ink.distance(unary_union(a)) for a in [holes,vias])>=.15
 rings=[[[[-x,y] for x,y in r.coords] for r in [p.exterior,*p.interiors]] for p in ink.geoms]
 Path('preview.json').write_text(json.dumps(rings))
