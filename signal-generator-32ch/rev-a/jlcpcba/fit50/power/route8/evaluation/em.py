"""3D FDTD of J1 footprint, 32 differential lumped inputs and outputs."""
from pathlib import Path
import json,sys,os
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
here=Path(__file__).resolve().parent
mode=sys.argv[1]
fine=mode=='fine'
assert mode in ('all','fine','even','one')
out=here/'work'/mode
out.mkdir(exist_ok=True,parents=True)
os.chdir(out)
geo=json.loads((here/'j1.json').read_text())
j1={}
for n,r,_,g in geo:
    if r.startswith('J1.') and r[3:].isdigit() and 1<=int(r[3:])<=68:
        x,y=(np.min(g,axis=0)+np.max(g,axis=0))/2
        j1[int(r[3:])]=(n.lstrip('/'),float(x),float(y))
assert len(j1)==68
fd=openEMS(NrTS=int(os.getenv('STEPS',{'all':'10500','fine':'12100','even':'4800','one':'4800'}[mode])),EndCriteria=1e-5,OverSampling=8)
fd.SetGaussExcite(0,10e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
grid=cs.GetGrid();grid.SetDeltaUnit(.001)
pitch=1.27/(8 if fine else 6)
# Center the grid on the first signal pair. Ground lands and anti-pads use same mesh.
for dim,c,a,b in [('x',55.915,13,62),('y',39.69,37,49)]:
    core=c+pitch*np.arange(np.floor((a-c)/pitch),np.ceil((b-c)/pitch)+1)
    margin=np.cumsum([.2,.3,.45,.7,1,1.5,2,3,4])
    grid.AddLine(dim,np.round(np.r_[core[0]-margin[::-1],core,core[-1]+margin],7))
z=np.array([0,.1,.26,.46,.66,.84,1.02,1.20,1.38,1.50,1.60])

tail=np.array([.1,.2,.3,.4,.5,.6,.7,.8,.9,1,1.3,1.9,2.8,4.2])
grid.AddLine('z',np.round(np.r_[-tail[::-1],z,1.6+tail],6))
fr=cs.AddMaterial('FR4',epsilon=4.2,kappa=.01)
metal=cs.AddMetal('PEC')
fr.AddBox([9,33,0],[66,50,1.6],priority=1)
for h in [.1,.66,1.5]:
    metal.AddBox([9,33,h],[66,50,h],priority=2)
for pin,(net,x,y) in j1.items():
    if pin>4:

        fr.AddCylinder([x,y,0],[x,y,1.6],radius=.85,priority=3)
    metal.AddCylinder([x,y,0],[x,y,1.6],radius=.45,priority=5)
    for h in [0,1.6]:
        metal.AddCylinder([x,y,h-.015],[x,y,h+.015],radius=.65,priority=6)
    if pin<=4:continue
    metal.AddCylinder([x,y,-.8],[x,y,2.4],radius=.20,priority=7)
for ch in range(32):
    p,x,y=j1[5+2*ch];n,u,v=j1[6+2*ch]
    assert p==f'CH{ch:02}_P' and n==f'CH{ch:02}_N' and x==u and abs(v-y-3.81)<1e-6
    active=mode in ('all','fine') or (mode=='even' and ch%2==0) or (mode=='one' and ch==15)
    for side,h in enumerate([-.9,2.5]):
        # PEC center leads end at the differential source/load plane
        for b in (y,v):
            metal.AddBox([x,b,min(h,h+(.2 if side==0 else -.2))],[x,b,max(h,h+(.2 if side==0 else -.2))],priority=8)
        fd.AddLumpedPort(32*side+ch+1,100,[x,y,h],[u,v,h],'y',excite=int(active and side==0),priority=10)
fd.Write2XML(str(out/'model.xml'))
