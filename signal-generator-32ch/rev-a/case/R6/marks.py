from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import xml.etree.ElementTree as ET
from pathlib import Path
import os,sys,math
os.chdir(Path(__file__).resolve().parent)
import shapely as sh
class Pen(BasePen):
 def __init__(self):super().__init__(None);self.g=sh.Polygon()
 def _moveTo(self,p):self.v=[p]
 def _lineTo(self,p):self.v.append(p)
 def _curveToOne(self,a,b,c):
  p=self.v[-1]
  for i in range(1,7):
   t=i/6;u=1-t
   self.v.append(tuple(u**3*x+3*u*u*t*y+3*u*t*t*z+t**3*w for x,y,z,w in zip(p,a,b,c)))
 def _closePath(self):self.g=self.g.symmetric_difference(sh.Polygon(self.v).buffer(0))
pen=Pen()
parse_path(ET.parse('rcnp-header.svg').find('.//{*}path').get('d'),pen)
logo=pen.g.simplify(.045)
import json
import shapely as sh
from shapely import affinity as af
from fontTools.ttLib import TTFont
f=TTFont('C:/Windows/Fonts/arialbd.ttf')
glyphs=f.getGlyphSet()
letters=[]
offset=0
for c in 'OUTPUT':
 g=glyphs[f.getBestCmap()[ord(c)]]
 p=Pen();p.glyphSet=glyphs;g.draw(p)
 letters.append(af.translate(p.g,offset,0))
 offset+=g.width+100
# Scale from the common artwork. Thicken fine strokes separately before spacing.
def round_strokes(g):
 return g.buffer(-.53,quad_segs=5).buffer(.53,quad_segs=5).simplify(.009)
def row(chars,width,y,inc,spacing):
 out=[]
 for g in chars:
  g=round_strokes(g.buffer(inc,quad_segs=4))
  assert g.geom_type=='Polygon' and g.is_valid
  x=(out[-1].bounds[2]+spacing if out else 0)-g.bounds[0]
  out.append(af.translate(g,x,0))
 g=sh.union_all(out)
 a,b,c,d=g.bounds
 print('row',c-a,d-b)
 assert c-a<=width
 return af.translate(g,47.5-(a+c)/2,y-(b+d)/2)
a,b,c,d=logo.bounds
k=34/(c-a)
parts=sorted(sh.get_parts(af.scale(logo,k,-k,origin=(0,0))),key=lambda p:p.bounds[0])
em=parts.pop(max(range(len(parts)),key=lambda i:parts[i].area))
em=round_strokes(em)
# Strengthen the narrow diagonal island. Preserve all six counters.
for ring in em.interiors:
 island=sh.Polygon(ring)
 if sh.maximum_inscribed_circle(island,tolerance=.002).length<.5:
  em=em.difference(island.buffer(.35,quad_segs=6))
assert len(em.interiors)==6
a,b,c,d=em.bounds
em=af.translate(em,47.5-(a+c)/2,46-(b+d)/2)
word=row(parts,43,25,.34,1.24)
top=sh.union_all([word,em])
front=row([af.scale(g,.0039,.0039,origin=(0,0)) for g in letters],48,23.15,.075,1.3)
def paths(g):
 for p in sh.get_parts(g):
  print([round(t,3) for t in p.bounds],len(p.interiors),round(p.area,1),sh.get_num_coordinates(p))
 return [[[list(pt) for pt in ring.coords] for ring in [p.exterior,*p.interiors]] for p in sh.get_parts(g)]
Path('marks.json').write_text(json.dumps([paths(top),paths(front)]))
