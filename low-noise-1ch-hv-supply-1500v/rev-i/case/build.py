import vtk,cadquery as cq, shapely as sh
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import xml.etree.ElementTree as ET
from pathlib import Path
import os,sys,math
os.chdir(Path(__file__).resolve().parent)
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
x0,y0,x1,y1=logo.bounds
def xy(pt,x,y,w):return x+(pt[0]-(x0+x1)/2)*w/(x1-x0),y-(pt[1]-(y0+y1)/2)*w/(x1-x0)
signature=['By NK & Codex','Jan. 1, 2027']
holes=[(13,57),(147,57),(13,111),(147,111)]
pads=[(15,81,'TP07','LV_GND'),(39,81,'TP10','MON_OUT')]
silk=[(98,89,2.15,signature[0]),(98,83,2.15,signature[1]),(98,99,1.8,'HV01    /    REV I'),(27,69,1.5,'MON   1/1000'),(15,76,1.5,'GND'),(39,76,1.5,'MON+')]
pcb=['''(kicad_pcb (version 20240108) (generator "hv01")
(general (thickness 1.6)) (paper "A4")
(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (37 "F.SilkS" user "F.Silkscreen") (39 "F.Mask" user) (44 "Edge.Cuts" user) (49 "F.Fab" user))
(setup (pad_to_mask_clearance 0))
(net 0 "") (net 1 "LV_GND") (net 2 "MON_OUT")
(gr_rect (start 8 4) (end 152 68) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts"))''']
for i,(x,y,r,n) in enumerate(pads,1):
 pcb.append(f'''(footprint "MON_4mm" (layer "F.Cu") (at {x} {120-y})
 (property "Reference" "{r}" (at 0 -4) (layer "F.SilkS") (effects (font (size 1 1)(thickness 0.16))))
 (attr smd exclude_from_pos_files exclude_from_bom)
 (pad "1" smd circle (at 0 0) (size 4 4) (layers "F.Cu" "F.Mask") (net {i} "{n}")))''')
for i,(x,y) in enumerate(holes):
 pcb.append(f'(footprint "Hole" (layer "F.Cu") (at {x} {120-y}) (property "Reference" "H{i+1}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15)))) (attr exclude_from_pos_files exclude_from_bom) (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask")))')
for x,y,h,t in silk:
 pcb.append(f'(gr_text "{t}" (at {x} {120-y}) (layer "F.SilkS") (effects (font (size {h} {h}) (thickness 0.27))))')
for tri in sh.constrained_delaunay_triangles(logo).geoms:
 pts=' '.join(f'(xy {a:.5f} {120-b:.5f})' for a,b in (xy(v,64,90,21) for v in list(tri.exterior.coords)[:-1]))
 pcb.append(f'(gr_poly (pts {pts}) (stroke (width 0) (type default)) (fill solid) (layer "F.SilkS"))')
Path('MON-study.kicad_pcb').write_text('\n'.join(pcb+[')']))
print('logo',logo.bounds,flush=True)
C=cq.Workplane
def box(x,y,z,w,d,h,r=0):
 a=C().box(w,d,h,centered=(True,True,False)).translate((x,y,z))
 return a.edges('|Z').fillet(r) if r else a
def cyl(x,y,z,r,h):return C().center(x,y).circle(r).extrude(h).translate((0,0,z))
def front(x,z,y,r,h):return C('XZ').center(x,z).circle(r).extrude(h).translate((0,y,0))
def mark(x,y,z,w,h):
 def wire(r):return cq.Wire.makePolygon([cq.Vector(*xy(v,x,y,w),z) for v in list(r.coords)[:-1]],close=True)
 return cq.Compound.makeCompound([cq.Solid.extrudeLinear(wire(g.exterior),[wire(i) for i in g.interiors],(0,0,h)) for g in logo.geoms])
def word(x,y,z,t,h,plane='XY',depth=.06):
 return C(plane).text(t,h,depth,font='Arial',kind='bold',combine=False).translate((x,y,z))
A=cq.Assembly(name='HV01-I')
items={}
def add(n,o,c):
 s=cq.Compound.makeCompound(o.vals()) if isinstance(o,C) else o
 assert s.isValid(),n
 rgb=[v/255 for v in bytes.fromhex(c)]
 A.add(s,name=n,color=cq.Color(*rgb));items[n]=(s,rgb)
navy='193147';white='F4F7F2';gold='EAB556';gray='C8D3DC';black='19242E';mint='52D9CB'
tray=box(80,60,0,160,120,52,6).cut(box(80,60,3,154,114,52,3))
lid=box(80,60,52,160,120,3,6)
board=box(80,84,39,144,64,1.6)
for x,z,r in [(27,26,5.4),(70,26,6.5),(131,26,11.5)]:tray=tray.cut(front(x,z,5,r,8))
tray=tray.cut(box(44,118,33.5,15,6,6))
for x,y in holes:
 board=board.cut(cyl(x,y,38,1.6,4))
 tray=tray.union(cyl(x,y,3,3.6,36)).cut(cyl(x,y,28,1.25,12))
for x,y in [(8,8),(152,8),(5,111),(155,111)]:
 tray=tray.union(cyl(x,y,3,2.85 if y>100 else 4,49)).cut(cyl(x,y,40,1.25,14))
 lid=lid.cut(cyl(x,y,51,1.7,5)).cut(cyl(x,y,53.4,3.1,2))
 add('lid_bolt'+str(x)+'_'+str(y),cyl(x,y,53.4,2.8,1.45).cut(box(x,y,54.3,4,.65,1)),gray)
for x,y,r,n in pads:
 lid=lid.union(cyl(x,y,41,4.5,11)).cut(cyl(x,y,40,1.5,17))
 lid=lid.cut(cq.Solid.makeCone(1.5,3,3,(x,y,42))).cut(cyl(x,y,45,3,8)).cut(cq.Solid.makeCone(3,4,2.6,(x,y,52.5)))
 add(r,cyl(x,y,40.6,2,.04),gold)
 add('ink_'+r,word(x,y+4,40.6,r,1.55),white)
add('tray',tray,'D6E1E7');add('board',board,'096952')
stamp=mark(117,76,55,35,.45)
lid=lid.union(stamp)
add('lid',lid,navy)
add('lid_logo',mark(117,76,55.45,35,.04),white)
add('silk_logo',mark(64,90,40.6,21,.06),white)
for i,(x,y,h,t) in enumerate(silk):add('ink_'+str(i),word(x,y,40.6,t,h*1.32),white)
for i,(x,y,t,h,c) in enumerate([(27,94,'MON   1/1000',3.7,white),(15,72,'GND',3.2,white),(39,72,'+',5,gold),(47,37,'HV01',13,white),(47,25,'PMT SUPPLY    /    REV I',3.5,mint),(117,45,'+1500 V     1 mA',4,white)]):add('lid_text'+str(i),word(x,y,55,t,h),c)
for i,(x,t) in enumerate([(27,'VOLTAGE'),(70,'HV ON/OFF'),(131,'HV OUT')]):add('panel'+str(i),word(x,0,45,t,4.1,'XZ'),navy)
add('set_shaft',front(27,26,22,5,28),black)
add('dial',front(27,26,-6,14,16).edges().fillet(1),navy)
add('index',box(27,-22.1,32,1.4,.2,6),white)
add('switch',front(70,26,20,6,24),black)
add('button',front(70,26,-4,5,3),'E88636')
add('lemo_barrel',front(131,26,41,11,48).cut(front(131,26,4,8,14)),gray)
add('flange',front(131,26,0,13,2).cut(front(131,26,1,11,4)),'9AAAB9')
add('insulator',front(131,26,4,8,9).cut(front(131,26,5,2,12)),white)
add('socket',front(131,26,4,2,6),gold)
add('guard',box(103,27,3,3,48,47),'E6B85C')
add('USB',box(44,114,34,12,12,5).cut(box(44,119,35,9,5,3)),black)
add('T1_envelope',box(80,85,14,32,30,25,2),navy)
for k in range(6):add('CW'+str(k),box(110+15*(k%3),73+23*(k//3),22,9,16,17,1),gold)
print('export',flush=True)
A.export('HV01-I.step');A.export('HV01-I.glb')
for n in ['lid','tray','guard']:items[n][0].exportStl(n+'.stl',.03,.12)
exec(Path('render.py').read_text(encoding='utf-8-sig'))


