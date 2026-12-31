import sys,os,math,csv
from pathlib import Path
import subprocess
wd=Path(os.environ['Y3_WORK'])
dst=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
pcb=wd/'pcb/pulser-417.kicad_pcb'
assert pcb.read_bytes()==(dst/pcb.name).read_bytes()
assert (wd/'docs/probes.csv').read_bytes()==(dst/'probes.csv').read_bytes()
subprocess.run([os.getenv('KICAD_CLI','kicad-cli'),'pcb','export','step','--force','--no-dnp','--no-board-body','--user-origin','99.4x80mm','-o',str(wd/'chips.step'),str(pcb)],check=True)
sys.path.insert(0,str(wd/'design'))
from parts import *
def gap(x,y,w,h):
 return math.hypot(max(0,abs(x)-w/2),max(0,abs(y)-h/2))
probes=list(csv.reader(open(wd/'docs/probes.csv')))[1:]
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
reader=STEPControl_Reader()
reader.ReadFile(str(wd/'chips.step'))
reader.TransferRoots()
t=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID)
solids=[]
while t.More():
 o=t.Current();b=Bnd_Box();BRepBndLib.AddOptimal_s(o,b)
 a=(*b.CornerMin().Coord(),*b.CornerMax().Coord())
 solids.append((o,a))
 t.Next()
def cyl(x,y,r):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,-4),gp_Dir(0,0,1)),r,4).Shape()

from itertools import combinations
def name(a):
 return min((math.hypot(X-(a[0]+a[3])/2,Y+(a[1]+a[4])/2),ref) for ref,(k,n,X,Y,angle) in parts.items() if ref not in dnp)[1]
def pairdist():
 for (o,a),(p,b) in combinations(solids,2):
  if a[2]>0 or b[2]>0 or name(a)==name(b):continue
  if any(max(a[i],b[i])-min(a[i+3],b[i+3])>.75 for i in range(3)):continue
  yield (round(BRepExtrema_DistShapeShape(o,p).Value(),4),name(a),name(b))
assert min(pairdist())[0]>0
assert {name(a) for o,a in solids}>=set(parts)-dnp-{'BT1','J1','SW1'}
# Confirm all three SOT-23 leads at correct land centres, not just the STEP angle.
for ref in ('U5','Q1'):
 o,=[o for o,a in solids if name(a)==ref]
 k,ns,x,y,angle=parts[ref]
 for dx,dy,*_ in padlist(catalog[k][3]):
  side=-1 if angle==180 else 1
  assert BRepExtrema_DistShapeShape(o,cyl(x+side*dx,y+side*dy,.08)).Value()<1e-6
  assert BRepExtrema_DistShapeShape(o,cyl(x-side*dx,y+side*dy,.08)).Value()>.1
rows=[]
for j,net,u,v,d in probes:
 x,y,r=31.15-float(u),float(v),float(d)/2
 def distances(rad):
  col=cyl(x,y,rad)
  return sorted((round(BRepExtrema_DistShapeShape(o,col).Value(),4),tuple(round(i,3) for i in a)) for o,a in solids if a[0]-4<x<a[3]+4 and a[1]-4<-y<a[4]+4 and a[2]<0)
 padgap=distances(r)[0][0];center=distances(.001)[0][0]+.001
 # Allow 0.10 mm radial error on a straight 0.30 mm needle over 4 mm.
 needle=distances(.25)[0][0]
 # Bound SW1 incl actuator and J1 bottom projections (SMA fingers or LEMO pins).
 pads=[];bodies=[(gap(x-4.1,y-12.4,8.2,8)-r,'J1')]
 for dx,dy,*_ in padlist('J1_EDGE_EPL'):
  pads.append((math.hypot(x-4.1-dx,y-12.4-dy)-r-.8,'J1'))
 for dy in (-2.54,2.54):pads.append((gap(x-2.5,y-12.4-dy,4.4,1.3)-r,'J1'))
 for other,_,ou,ov,od in probes:
  if j!=other: pads.append((round(math.hypot(float(ou)-float(u),float(ov)-y)-r-float(od)/2,4),other))

 for ref,(k,ns,X,Y,a) in parts.items():
  if ref in ['BT1','J1']:continue
  w,h={'TLV803S':(2.6,3.05),'15R':(1.1,.60),'47R':(1.1,.60),'18nH':(1.75,1.09),'and2':(2.7,2.15),'npn':(2.6,3.05),'ldo':(3.25,3.1),'gate':(3.25,3.1),'10u':(2.2,1.5),'MSK12C02':(6.8,2.8)}.get(k,(1.75,.95))
  c,s=round(math.cos(math.radians(a))),round(math.sin(math.radians(a)))
  dx,dy=c*(x-X)-s*(y-Y),s*(x-X)+c*(y-Y)
  if ref not in dnp:bodies.append((round(gap(dx,dy,w,h)-r,4),ref))
  for i,(px,py,pw,ph,*_) in enumerate(padlist(catalog[k][3])):
   pads.append((round(gap(dx-px,dy-py,pw,ph)-r,4),ref+'.'+str(i+1)))
 assert r>=.25 and needle>0 and padgap>=.30 and min(bodies)[0]>=.30 and min(pads)[0]>=.20,j
 rows.append([j,net,d,needle,round(r-.25,4),padgap,round(center,4),*min(pads),*min(bodies)])
assert len(rows)==12
with (dst/'clearances.csv').open('w',newline='') as f:
 csv.writer(f).writerows([['TP','net','diameter_mm','STEP_probe_clearance_mm','tip_margin_mm','STEP_edge_gap_mm','STEP_center_distance_mm','land_gap_mm','nearest_land','envelope_gap_mm','nearest_envelope'],*rows])
