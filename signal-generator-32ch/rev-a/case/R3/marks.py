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
def fit(g,x,y,size,top):
 a,b,c,d=g.bounds
 k=size/((c-a) if top else (d-b))
 g=af.scale(af.translate(g,-(a+c)/2,-(b+d)/2),k,-k if top else k,origin=(0,0))
 g=af.translate(g,x,y).simplify(.025)
 print(g.bounds,g.area,len(sh.get_parts(g)),sh.get_num_coordinates(g))
 return [[[list(pt) for pt in ring.coords] for ring in [p.exterior,*p.interiors]] for p in sh.get_parts(g)]
Path('marks.json').write_text(json.dumps([fit(logo,47.5,18.6,26,True),fit(sh.union_all(letters),47.5,23.1,4.6,False)]))
