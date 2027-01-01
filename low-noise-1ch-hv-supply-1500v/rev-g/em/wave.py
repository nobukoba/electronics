from geometry import *
from openEMS import openEMS
from CSXCAD import ContinuousStructure
import numpy as np,sys,os
h,guard,source,pad=map(int,sys.argv[1:5])
case=f'w{h}-{guard}-{source}-{pad}'
refined='pml' in sys.argv
if refined:case='p'+case[1:]
folder=cache/case
folder.mkdir(parents=True,exist_ok=True)
fd=openEMS(NrTS=(64000 if h==2 and source==4 else 34000) if refined else 14000,EndCriteria=1e-6,OverSampling=8)
fc=3e8 if refined else 1e9
fd.SetGaussExcite(fc,fc)
fd.SetBoundaryCond(['PML_8' if refined else 'MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
grid=cs.GetGrid();grid.SetDeltaUnit(.001)
parts=model(guard)
axes=[]
for i,(dim,L) in enumerate(zip('xyz',[160,120,56])):
    coords=list(range(-pad,L+pad+1,h))+[p[i] for n,a,b in parts for p in [a,b]]
    lines=np.unique(coords).astype(float)
    grid.AddLine(dim,lines);axes.append(len(lines)-1)
pec=cs.AddMetal('Cu')
mat={}
for n,e,a,b in media():
    if n not in mat:mat[n]=cs.AddMaterial(n,epsilon=e,kappa=0.002 if n=='FR4' else 0.001)
    mat[n].AddBox(list(a),list(b),priority=2)
for n,a,b in parts:pec.AddBox(list(a),list(b),priority=10)
ps=[]
for i,(x,y) in enumerate(ports.values()):
    ps.append(fd.AddLumpedPort(i+1,50,[x,y,8],[x,y,12],'z',excite=int(i==source),priority=20))
if source==0 and pad==24:
    for key,typ in [('E',10),('H',11)]:
        d=cs.AddDump(key,dump_type=typ,file_type=1,frequency=[100e6,500e6])
        d.AddBox([0,0,0],[160,120,56])
cs.Write2XML(str(folder/'model.xml'))
if 'read' not in sys.argv:fd.Run(str(folder),numThreads=2)
freq=np.array([10,20,50,100,200,300,400,500,700,1000,1200,1500])*1e6
if refined:freq=freq[:8]
for p in ps:p.CalcPort(str(folder),freq)
S=np.array([p.uf_tot/ps[source].uf_inc for p in ps]);S[source]-=1
assert np.isfinite(S).all()
np.savez(cache/(case+'.npz'),s=S,axes=axes,frequency=freq)
print(case,axes,np.max(np.sum(abs(S)**2,axis=0)),20*np.log10(abs(S[:,3])))

