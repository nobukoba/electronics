"""Board-scale 3-D field screening. Grid-conformal PEC centre lines, not solid traces."""
import json,sys,os,math
from pathlib import Path
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
n=int(sys.argv[1]); step=1.27/n
steps=int(sys.argv[2]); mode=sys.argv[3]
out=Path('work',f'board{n}{mode}').resolve()
out.mkdir(parents=True,exist_ok=True)
g=json.load(open('geometry.json'))
_,pads,vias=json.load(open('sg32.json'))
fd=openEMS(NrTS=steps,EndCriteria=1e-5,OverSampling=10)
fd.SetGaussExcite(0,8e9);fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
mesh=cs.GetGrid();mesh.SetDeltaUnit(.001)
# z positive down from solder side of FPGA
Z=[0,.838,1.5384];ref=[.10,.66,1.4384]
def xy(x,y):return round((x-55.9)/step),round((y-39.7)/step)
def mm(i,j):return [round(55.9+step*i,3),round(39.7+step*j,3)]
def xyz(a):return mm(*a[:2])+[Z[a[2]]]
fr=cs.AddMaterial('FR4',epsilon=4.2,kappa=.01)
pec=cs.AddMetal('Cu')
fr.AddBox([0,0,0],[75,50,Z[2]],priority=1)
for h in ref:pec.AddBox([0,0,h],[75,50,h],priority=2)
cols={};paths={};taken={};fixes=0
for key,p in sorted(g.items()):
 for a,b in zip(p,p[1:]):
  if a[2]!=b[2]:cols[xy(*a[:2])]=key
 cols[xy(*p[-1][:2])]=key
for net,(x,y),*extra in vias:
 if net=='/GND':cols[xy(x,y)]='GND'
for key,p in g.items():
 for x,y,l in p:
  i,j=xy(x,y)
  if (i,j,l) in taken and taken[i,j,l]!=key:print('shared endpoint',key,taken[i,j,l])
  taken[i,j,l]=key
for key,p in sorted(g.items()):
 pts=[]
 for a,b in zip(p,p[1:]):
  i,j=xy(*a[:2]);k,l=xy(*b[:2]);z=a[2]
  if not pts:pts.append((i,j,z))
  if z!=b[2]:
   assert (i,j)==(k,l)
   pts.append((k,l,b[2]));continue
  x0,y0=i,j
  while (i,j)!=(k,l):
   options=[]
   for u,v in [(i+int(np.sign(k-i)),j),(i,j+int(np.sign(l-j)))]:
    if (u,v)==(i,j):continue
    dist=abs((u-x0)*(l-y0)-(v-y0)*(k-x0))
    fail=taken.get((u,v,z),key)!=key or cols.get((u,v),key)!=key
    options.append((fail,dist,u,v))
   fail,_,i,j=min(options)
   if fail:fixes+=1;print('touch',key,i,j,z)
   pts.append((i,j,z));taken[i,j,z]=key
 paths[key]=pts
assert not fixes
for pt,key in taken.items():assert cols.get(pt[:2],key)==key
bounds=np.array([mm(i,j) for i,j in cols]+[mm(i,j) for i,j,z in taken])
for dim,c,hi,a,b in zip('xy',[55.9,39.7],[75,50],bounds.min(0),bounds.max(0)):
 core=c+np.arange(math.floor((a-c-1)/step),math.ceil((b-c+1)/step)+1)*step
 end=np.cumsum([.21,.30,.43,.62,.85,1.2,1.7,2.4,3.4,4.8])
 mesh.AddLine(dim,np.round(np.r_[core[0]-end[::-1],core,core[-1]+end],3))
tail=np.array([.16,.40,.76,1.30,2.11,3.32,5.14,7.87,11.97])
mesh.AddLine('z',np.round(np.r_[-tail[::-1],0,.1,.32,.66,.838,1.14,1.4384,Z[2],Z[2]+tail],7))
for (i,j),key in cols.items():
 x,y=mm(i,j)
 end=Z[2]
 if key!='GND':
  j1=xy(*g[key][-1][:2])==(i,j)
  rad=.70 if j1 else .32
  for h in ref:fr.AddCylinder([x,y,h-.02],[x,y,h+.02],radius=rad,priority=4)
  if j1:end+=.4
 pec.AddCurve([[x,x],[y,y],[0,end]],priority=8)
for ch in range(32):
 ends=[]
 for r,pn in enumerate('PN'):
  key=f'/CH{ch:02}_{pn}'
  pts=paths[key]
  # Compress collinear steps before exporting
  a=np.array([xyz(v) for v in pts])
  keep=np.r_[True,np.any(abs(np.diff(a,n=2,axis=0))>1e-6,axis=1),True]
  pec.AddCurve(a[keep].T,priority=7)
  x,y,z=a[0]
  assert not any(math.dist([x,y],mm(i,j))<=.34 for i,j in cols if cols[i,j]!='GND')
  active=mode=='all' or (mode=='single' and ch==15) or (mode=='even' and ch%2==0)
  fd.AddLumpedPort(2*ch+1+r,50,[x,y,.10],[x,y,0],'z',excite=0,priority=11)
  if active:cs.AddExcitation('drive'+str(2*ch+r),exc_type=0,exc_val=[0,0,(-1)**r]).AddBox([x-.01,y-.01,0],[x+.01,y+.01,.1],priority=11)
  ends.append([*a[-1,:2],Z[2]+.4])
 assert ends[0][0]==ends[1][0]
 fd.AddLumpedPort(65+ch,100,ends[0],ends[1],'y',excite=0,priority=11)
print('grid',step,'cells',np.prod([len(mesh.GetLines(i)) for i in range(3)]),len(cols),len(taken))
fd.Write2XML(str(out/'model.xml'))
