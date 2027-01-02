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
  for i in range(1,17):
   t=i/16;u=1-t
   self.v.append(tuple(u**3*x+3*u*u*t*y+3*u*t*t*z+t**3*w for x,y,z,w in zip(p,a,b,c)))
 def _closePath(self):self.g=self.g.symmetric_difference(sh.Polygon(self.v).buffer(0))
# https://www.rcnp.osaka-u.ac.jp/ja/common/img/head_logo.svg (first path)
import hashlib
def official():
    d=ET.parse('../../../../case/R6/rcnp-header.svg').find('.//{*}path').get('d')
    assert hashlib.sha256(d.encode()).hexdigest()=="4157b58f16cf6c9282b6249975bfab602241d683877bad3246b591a26b8b67d7"
    pen=Pen()
    parse_path(d,pen)
    a,b,c,e=pen.g.bounds
    k=13.56/(c-a)
    return af.scale(af.translate(pen.g,-(a+c)/2,-(b+e)/2),k,k,origin=(0,0))

if __name__=="__main__":
    parts=sorted(official().geoms,key=lambda p:(len(p.interiors)==6,p.bounds[0]))
    assert [len(p.interiors) for p in parts]==[1,0,0,1,6]
    rings = [[[[round(x,6),round(y,6)] for x,y in r.coords] for r in [p.exterior,*p.interiors]] for p in parts]
    Path('silk_logo.json').write_text(json.dumps(rings)+'\n')
