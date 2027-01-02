from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import xml.etree.ElementTree as ET
from pathlib import Path
import json
from shapely import affinity as af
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
parse_path(ET.parse('../../../../case/R6/rcnp-header.svg').find('.//{*}path').get('d'),pen)
# Dimensions in mm, positive Y down relative to centre of the silk.
letters = sorted(pen.g.geoms, key=lambda p:p.bounds[0])
symbol = max(letters,key=lambda p:p.area)
letters.remove(symbol)
def place(p, scale, x, y):
    a,b,c,d = p.bounds
    p = af.translate(p,-(a+c)/2,-(b+d)/2)
    return af.translate(af.scale(p,scale,scale,origin=(0,0)),x,y)
parts = [place(p,.193,x,4.70).buffer(.02,quad_segs=3) for p,x in zip(letters,[-5.32,-1.86,1.97,5.52])]
# Remove sub-5 um SVG curve stubs before offsetting the straight edges.
original = place(symbol,.19,0,-2.44)
straight = original.simplify(.005)
assert original.boundary.hausdorff_distance(straight.boundary) <= .005
def corners(p):
    return len(p.exterior.coords)-1, sorted(len(r.coords)-1 for r in p.interiors)
emblem = straight.buffer(-.09,join_style='mitre')
assert corners(straight) == corners(emblem) == (16,[4,4,4,6,6,6])
parts.append(emblem)
assert [len(p.interiors) for p in parts]==[1,0,0,1,6]
for p in parts:
    print(p.bounds, p.buffer(-.08).geom_type,len(p.buffer(-.08).interiors))
    print([round(sh.Polygon(a).distance(p.exterior),3) for a in p.interiors])
rings = [[[[round(x,5),round(y,5)] for x,y in r.coords] for r in [p.exterior,*p.interiors]] for p in parts]
Path('silk_logo.json').write_text(json.dumps(rings)+'\n')
