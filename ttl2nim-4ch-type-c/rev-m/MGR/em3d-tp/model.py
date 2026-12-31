"""Rev MGR-TP, MG57 complete enclosure envelope. PCB top z=0. Millimetres, KiCad minus (90,50)."""
from pathlib import Path
import numpy as np,csv,sys,os
from CSXCAD import ContinuousStructure
from openEMS import openEMS
root=Path(__file__).resolve().parent
mode=sys.argv[1];source=int(sys.argv[2])
name=mode+str(source)
fine=mode in ('fine','fineloss')
assert mode in ['full','bare','loss','fine','notvs','fineloss','floating','loaded'] and 1<=source<=16
path=Path(name).resolve()
path.mkdir(exist_ok=True)
fd=openEMS(NrTS=int(os.getenv('STEPS','100000')),EndCriteria=2e-5,OverSampling=6)
fd.SetGaussExcite(2.5e9,2.5e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
grid=cs.GetGrid();grid.SetDeltaUnit(.001)
mesh={}
def axis(dim,points):
 a=np.unique(np.round(points,6))
 a=np.r_[a[0]-np.array([24,19,14,9,5.5,3,1.3]),a,a[-1]+np.array([.7,1.65,3.2,5.5,8.5,12,16,20,24])]
 print(dim,len(a),np.diff(a).min())
 mesh[dim]=a
 grid.AddLine(dim,a)
xs=[-5.0,-4.35,-3.55,-2.6,-1.6,-.7,.25,1.5,2.6,3.5,4.2,4.8,5.46,6.06,6.46,6.86,7.6,8,8.35,8.6,9,9.4,9.65,10,10.4,11.14,11.54,11.94,12.35,12.7,13.2,13.55,13.9,14.55,15.25,16.2,17.3,18.5,19.7,20.8,21.875]
if fine:xs+= [(u+v)*.5 for u,v in zip(xs,xs[1:]) if v-u>.65]
axis('x',xs+[43.75-x for x in xs])
y=[0,.175,.4,.75,.95,1.125,1.4,1.95,2.54,3.05,3.55,4.25,5]
if fine:y+=[.575,1.68,2.25,2.8,3.3,3.9,4.6]
axis('y',list(np.linspace(-2.5,7,10))+[c+s*v for c in (12,22,32,42) for v in y for s in (-1,1)]+list(np.linspace(47,53,7)))
z=[-5.1,-4.3,-3.6,-3,-2.3,-1.6,-1.39,-.8,-.21,0,.25,.8,1.45,2.1,2.6,3.1,3.5,3.9,4.4,4.9,5.55,6.25,7,7.9,8.9,9.9]
if fine:z+=[-1.1,-.5,.5,1.15,1.8,2.35,2.85,4.15,4.65,5.25,5.9,6.6,7.45,8.4,9.4]
axis('z',z)
pec=cs.AddMetal('metal')
fr=cs.AddMaterial('FR4',epsilon=4.4,kappa=.015)
pt=cs.AddMaterial('insulator',epsilon=2.1,kappa=.0001)
air=cs.AddMaterial('aircuts',epsilon=1)
def box(a,b,p=10,m=pec):
 m.AddBox(start=np.minimum(a,b),stop=np.maximum(a,b),priority=p)
def cyl(m,p,a,b,r):m.AddCylinder(start=a,stop=b,radius=r,priority=p)
def slab(a,b,c,d,z):box([a,c,z],[b,d,z])
if mode!='bare':
 resin=cs.AddMaterial('resin',epsilon=3,kappa=.0015 if mode in ('loss','fineloss') else .015)
 exec((root/'voxel.py').read_text(encoding='utf-8-sig'))
 for lo,hi in blocks(root,mesh):
  box(lo,hi,1,resin)
box([-.7,0,-1.6],[44.45,50.5,0],6,fr)
for x in [1.5,42.25]:
 for y in [2.6,48.35]:
  def vert(m,p,r,a,b):cyl(m,p,[x,y,a],[x,y,b],r)
  vert(air,7,1.25,-1.6,0)
  if mode!='bare':
   vert(pec,11,1,-4.3,9.5);vert(pec,11,2,8.7,9.7);vert(pec,11,2.1,-4.2,-2.6)
# L2 plane, clearance for the eight feed pins.
for a,b in [(3.5,8),(10,33.75),(35.75,41.65)]:slab(a,b,.35,49.5,-.21)
for cx in [9,34.75]:
 for a,b in [(.35,10.875),(13.125,20.875),(23.125,30.875),(33.125,40.875),(43.125,49.5)]:slab(cx-1,cx+1,a,b,-.21)
# Approximate inner plane islands clear of connector PTHs and USB
for a,b,c in [(13.9,21.25,7.8),(21.65,25.85,7.8),(26.25,29.85,7.8)]:slab(a,b,c,49,-1.39)
# Grounded USB shell approximation
box([16.5,-.15,0],[25.5,6.6,3.3])
for x in [16.8,25.2]:box([x-.4,2,-1.6],[x+.4,6,0])
rows=list(csv.DictReader(open(root/'geometry.csv')))
ports=[]
def port(a,b):
 i=len(ports)+1
 ports.append(fd.AddLumpedPort(i,50,a,b,'z',excite=int(i==source),priority=20))
for side,cx,d in [('IN',9.0,1),('NIM',34.75,-1)]:
 for yc in [17,27,37]:
  slab(cx-4,cx+4,yc-2.8,yc+2.8,-1.6)
  for x in (cx-1.4,cx,cx+1.4):
   for yy in (yc-1.95,yc+1.95):
    box([x-.22,yy-.22,-1.6],[x+.22,yy+.22,0])
  slab(cx-4,cx+4,yc-.6,yc+.6,0)
  for x in [cx-2.54,cx+2.54]:slab(x-.4,x+.4,yc-2.46,yc+2.46,0)
  for x in (cx-4,cx-2.54,cx,cx+2.54,cx+4):
   box([x-.22,yc-.22,-1.6],[x+.22,yc+.22,0])
 for j,y in enumerate([12,22,32,42],1):
  for r in rows:
   if r['net']!=side+str(j):continue
   x,u,w,h,x2,u2=map(float,list(r.values())[2:])
   x-=90;u-=50;x2-=90;u2-=50
   if r['kind']=='line':
    # Maintain electrical continuity of sub-cell tracks on the Yee lattice.
    def cell(x,y):
     return [mesh[k][np.argmin(abs(mesh[k]-v))] for k,v in zip('xy',(x,y))]
    a0=cell(x,u)
    for f in np.linspace(0,1,1+int(np.ceil(np.hypot(x2-x,u2-u)/.07)))[1:]:
     b0=cell(x+f*(x2-x),u+f*(u2-u))
     if a0!=b0:slab(min(a0[0],b0[0])-.04,max(a0[0],b0[0])+.04,min(a0[1],b0[1])-.04,max(a0[1],b0[1])+.04,0)
     a0=b0
    if np.hypot(x2-x,u2-u)<.16:continue
    t=np.arctan2(u2-u,x2-x);a,b=-np.sin(t)*w/2,np.cos(t)*w/2
    pec.AddPolygon(points=[[x+a,x2+a,x2-a,x-a],[u+b,u2+b,u2-b,u-b]],norm_dir='z',elevation=0,priority=11)
   else:
    slab(x-w/2,x+w/2,u-h/2,u+h/2,0)
    if r['kind']=='pth':slab(x-w/2,x+w/2,u-h/2,u+h/2,-1.6)
  def pos(x,u,z):return [cx+d*x,y+u,z]
  def local(a,b,p=14,m=pec):box(pos(*a),pos(*b),p,m)
  cyl(pec,10,pos(-14.04,0,3.5),pos(-3.54,0,3.5),3.4)
  local([-3.54,-3.5,.25],[3.46,3.5,7],10)
  local([-14,-1.4,2.1],[1.4,1.4,4.9],12,pt)
  local([-1.1,-1.12,.25],[1.1,1.12,2.45],15,pt)
  for z0 in [2.1,4.9]:local([-14,-1.4,z0],[1.4,1.4,z0])
  for s in [-1,1]:
   local([-14,s*1.4,2.1],[1.4,s*1.4,4.9])
   for a in [-2.54,2.54]:
    local([a-.4,s*2.54-.4,-3],[a+.4,s*2.54+.4,2.1])
    local([a-.7,s*2.54-.7,0],[a+.7,s*2.54+.7,0])
  local([1.4,-1.4,2.1],[1.4,1.4,4.9])
  local([-14,-.4,3.1],[.4,.4,3.9])
  local([-.4,-.4,-3],[.4,.4,3.5],16)
  port(pos(-14,0,2.1),pos(-14,0,3.1))
  # Planar shunt equivalent at the closest Yee node, with a direct return to L2.
  tx,ty,cap=(13.2,y+.175,.42) if side=='IN' else (30.55,y-.4,.20)
  if mode!='notvs':
   tv=cs.AddLumpedElement('TVS'+side+str(j),ny=2,caps=True)
   tv.SetCapacity(cap*1e-12)
   tv.AddBox([tx,ty,-.21],[tx,ty,0],priority=19)
  gx,gy=(13.2,y-1.4) if side=='IN' else (30.55,y-1.95)
  box([gx-.17,gy-.17,-1.6],[gx+.17,gy+.17,0])
  xp=14.55 if side=='IN' else 30.2
  port([xp,y+.95,-.21],[xp,y+.95,0])
exec((root/'pads.py').read_text(encoding='utf-8-sig'))
if os.getenv('FIELDS')=='1' and mode=='full' and source in (3,12):
 for typ,kind in [(10,'E'),(11,'H')]:
  dump=cs.AddDump(kind,dump_type=typ,file_type=1,frequency=[1e9,4e9])
  dump.AddBox([-8,-3,-5.1],[50,53,9.9])
cs.Write2XML(str(path/'model.xml'))
if 'read' not in sys.argv:fd.Run(str(path),numThreads=int(os.getenv('THREADS','1')))
freq=np.arange(1,501)*1e7
for p in ports:p.CalcPort(str(path),freq)
S=np.array([p.uf_tot/ports[source-1].uf_inc for p in ports])
S[source-1]-=1
assert np.isfinite(S).all()
np.savez_compressed(root/(name+'.npz'),S=S,freq=freq)
print(name,20*np.log10(abs(S[:,99])),np.max(np.sum(abs(S)**2,axis=0)))
