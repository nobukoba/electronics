"""Y4G only. Inspect KiCad 10 metric 4.6 Gerbers in the actual Standard or bottom-only PCBA draft ZIP.
Requires shapely 2. Fail on unsupported drawing primitives. Not a substitute for factory review.
"""
from pathlib import Path
import csv,json
dst=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
from zipfile import ZipFile
import re,sys,os,math
from shapely.geometry import LineString,box,Point,Polygon
from shapely.ops import unary_union
from itertools import combinations
bottom=sys.argv[1:]==['--bottom']
assert bottom or len(sys.argv)==1
order=dst/'bottom-only' if bottom else dst
prefix='Y4G-Bottom-' if bottom else 'Y4G-SMA-'
z=ZipFile(order/(prefix+('Gerber.zip' if bottom else 'DFM-Gerber.zip')))
assert any(n.endswith('.gtp') for n in z.namelist())== (not bottom)
def read(ext):return z.read(next(n for n in z.namelist() if n.endswith(ext))).decode()
def layer(ext):
 s=read(ext);aps={int(i):(a,list(map(float,v.split('X')))) for i,a,v in re.findall(r'%ADD(\d+)([RC]),([\d.X]+)\*%',s)}
 assert '%FSLAX46Y46' in s and '%MOMM*%' in s and not any(tok in s for tok in ('%LPC','%AM','%SR','%LM'))
 net=ref='';reg=None
 for l in s.splitlines():
  if l.startswith('%TO.N,'):net=l[6:-2]
  if l.startswith('%TO.P,'):ref=l[6:-2]
  if l.startswith('%TD*'):ref=net=''
  if l.startswith('D'):a,v=aps[int(l[1:-1])]
  if l=='G36*':reg=[]
  if l=='G37*':
   yield net,'zone',Polygon(reg).buffer(0),ref
   reg=None
  if not l.startswith('X'):continue
  *p,k=map(int,re.findall(r'-?\d+',l));x,y=p[0]/1e6,p[1]/1e6
  if reg!=None:reg.append((x,y));continue
  r=v[0]/2
  if k==3:yield net,'pad',Point(x,y).buffer(r,64) if a=='C' else box(x-r,y-v[1]/2,x+r,y+v[1]/2),ref
  if k==1:
   if len(p)>2:
    # Filled pin-one dots export as two semicircles. Bound each with the outer disk.
    assert ext.endswith('o') and abs((x-X)*1e6-2*p[2])<1e-4 and y==Y and p[3]==0
    geo=Point(X+p[2]/1e6,Y+p[3]/1e6).buffer(r+math.hypot(*p[2:])/1e6,64)
   else:geo=LineString([(X,Y),(x,y)]).buffer(r,64)
   yield net,'line',geo,ref
  X,Y=x,y
holes=[]
for f in ['-PTH.drl','-NPTH.drl']:
 diam={}
 for l in read(f).splitlines():
  if l.startswith('T'):
   if 'C' in l:diam[l.split('C')[0]]=float(l.split('C')[1])
   else:r=diam[l]/2
  if l.startswith('X'):holes.append((r,Point(*map(float,l[1:].split('Y')))))

from shapely.ops import nearest_points
rows=[]
def check(side,feature,actual,limit):
 print(side,feature,round(actual,5))
 rows.append([side,feature,round(actual,5),limit,'PASS' if actual+1e-6>=limit else 'HOLD'])
def minsep(parts):
 return min(x.distance(y) for x,y in combinations(parts,2))
assert z.testzip() is None and len(holes)==26
check('both','hole_gap',min(x.distance(y)-r-q for (r,x),(q,y) in combinations(holes,2)),.45)
assert [(x,y) for x,y in re.findall(r'X(\d+)Y(\d+)D0[12]',read('gm1'))]==[('0','25500000'),('31150000','25500000'),('31150000','0'),('0','0'),('0','25500000')]
edge=box(0,0,31.15,25.5).boundary
pcb=(dst/'pulser-417.kicad_pcb').read_text('utf8')
texts=re.findall(r'^\t\(gr_text .*?^\t\)$',pcb,re.M|re.S)
assert texts
# KiCad 10 writes (size height width). Also measure both signature rows in Gerber.
check('both','text_height',min(float(re.search(r'\(size ([\d.]+) [\d.]+',t)[1]) for t in texts),1.)
check('both','text_width',min(float(re.search(r'\(thickness ([\d.]+)',t)[1]) for t in texts),.15)
with (order/(prefix+'CPL.csv')).open() as f:
 cpl=list(csv.DictReader(f))
with (order/(prefix+'BOM.csv')).open() as f:
 refs=[ref for row in csv.DictReader(f) for ref in row['Designator'].split(',')]
assert len(refs)==len(cpl)==len(set(refs))==(34 if bottom else 36) and set(refs)=={r['Designator'] for r in cpl}
for side in 'tb':
 cu=list(layer('g'+side+'l'))
 mask=unary_union([g for _,_,g,_ in layer('g'+side+'s')])
 silk=unary_union([g for _,_,g,_ in layer('g'+side+'o')])
 if side=='t':
  for title,yy in [('NK by Codex',19.80),('Jan. 1, 2027',17.95)]:
   assert any(f'(gr_text "{title}"' in t and 'F.SilkS' in t for t in texts)
   row=silk.intersection(box(0,yy-.88,10.1,yy+.88))
   assert not row.is_empty
   x0,y0,x1,y1=row.bounds
   assert 1.15<y1-y0<1.70 and 7.4<x1-x0<8
   assert row.distance(Point(18.5,13.25).buffer(10.2))>.50
   print(title,'ink mm',x1-x0,y1-y0,'mask gap',row.distance(mask))
 if side=='b':
  # Gerber coordinates, board viewed from the top. Bottom legend reads mirrored.
  for title,left,right in [('OFF',4.0,7.7),('ON',13.85,15.96)]:
   assert any(f'(gr_text "{title}"' in t and 'B.SilkS' in t for t in texts)
   row=silk.intersection(box(left,4.1,right,5.9))
   assert not row.is_empty and row.distance(mask)>=.15
   x0,y0,x1,y1=row.bounds
   assert y1-y0>=1 and x1-x0>=1.7
   print(title,'mask gap',row.distance(mask))
 check(side,'silk_to_mask',mask.distance(silk),.15)
 check(side,'silk_to_edge',silk.distance(edge),.15)
 check(side,'green_mask_dam',minsep(mask.geoms),.10)
 check(side,'routed_edge',min(g.distance(edge) for _,_,g,_ in cu),.20)
 nets={n:unary_union([g for t,k,g,f in cu if t==n]) for n,_,_,_ in cu}
 assert all(nets)
 check(side,'different_nets',minsep(nets.values()),.10)
 for R in sorted({r for r,x in holes}):
  check(side,'hole_%g_to_other_copper'%(2*R),min(x.distance(g)-R for r,x in holes if r==R for n,g in nets.items() if x.distance(g)>1e-5),.28 if R==.425 else .2)
 check(side,'different_net_pads',min(g.distance(h) for (n,k,g,f),(t,l,h,j) in combinations(cu,2) if n!=t and f and j and k==l=='pad'),.15)
 # Do not count the ends of a continuous trace as two tracks.
 gaps=[g.distance(h) for (n,k,g,f),(t,l,h,j) in combinations(cu,2) if n==t and k==l=='line' and not g.intersects(h) and LineString(nearest_points(g,h)).difference(nets[n]).length>1e-6]
 if gaps:check(side,'separate_same_net_segments',min(gaps),.25)
 check(side,'trace_width',min(float(v) for v in re.findall(r'\(width ([\d.]+)\)\s+\(layer "'+('F' if side=='t' else 'B')+r'\.Cu"\)',pcb)),.10)
 for r,pt in holes:
  if r in (.15,.425):
   pad=[g for n,k,g,f in cu if k=='pad' and g.contains(pt) and abs(g.area-math.pi*(.3 if r==.15 else .8)**2)<.001]
   assert pad and pad[0].boundary.distance(pt)-r>(.12 if r==.15 else .25)
 paste=[] if bottom and side=='t' else list(layer('g'+side+'p'))
 # Paste Gerbers omit net attributes. Match each opening geometrically.
 expected={r['Designator'] for r in cpl if r['Layer']==('Top' if side=='t' else 'Bottom')}-{'J1'}
 got=set()
 assert len(paste)==((0 if bottom else 2) if side=='t' else 87)
 for _,_,pad,_ in paste:
  ref,=[f.split(',')[0] for n,k,g,f in cu if k=='pad' and f and g.equals(pad)]
  got.add(ref)
 assert got==expected
 assert all(not g.intersects(h) for n,k,g,f in cu if f.startswith(('J1,','TP','C14,','C9,')) for _,_,h,_ in paste)
 assert any(f=='J1,5' and n=='OUT' and g.contains(Point(2.5,13.1)) for n,k,g,f in cu)==(side=='t')
 assert not any(pt.distance(g)<=r for r,pt in holes for n,k,g,f in paste)
with (order/'jlc-check.csv').open('w',newline='') as f:
 csv.writer(f,lineterminator='\n').writerows([['side','metric','actual_mm','minimum_mm','result'],*rows])
assert all(r[-1]=='PASS' for r in rows)
