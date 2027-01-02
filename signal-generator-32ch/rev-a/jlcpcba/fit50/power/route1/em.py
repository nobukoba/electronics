"""D1.2 ground return only. Coordinates relative to (29.5,10.6) mm."""
from pathlib import Path
from CSXCAD import ContinuousStructure
from openEMS import openEMS
import numpy as np,sys
case=sys.argv[1]
s=float(case.split('_')[1])
old=case.startswith('old')
out=Path('work',case)
out.mkdir(exist_ok=True,parents=True)
fd=openEMS(NrTS=24000,EndCriteria=1e-5,OverSampling=10)
fd.SetGaussExcite(0,5e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
g=cs.GetGrid();g.SetDeltaUnit(.001)
tail=np.cumsum([s*1.4,s*1.8,s*2.4,s*3.1,.25,.34,.5,.7,1,1.4,2,2.8])
for axis,a,b in [('x',-1.2,1.2),('y',-2.4,1.2)]:
 g.AddLine(axis,np.round(np.r_[a-tail[::-1],np.arange(a,b+s*.1,s),b+tail],7))
z=np.r_[-.4-tail[::-1],np.arange(-.4,0,s),0,.05,.1,.175,.25,.35,.45,.575,.7,.85,1,1.15,1.3,1.4,1.5,1.6,1.6+tail]
g.AddLine('z',np.unique(np.round(z,7)))
fr=cs.AddMaterial('FR4',epsilon=4.2,kappa=.01)
m=cs.AddMetal('PEC')
fr.AddBox([-16,-16,0],[16,16,1.6],priority=1)
for h in [.1,.7,1.5]:m.AddBox([-16,-16,h],[16,16,h],priority=2)
def via(x,y,power):
 if power:fr.AddCylinder([x,y,.02],[x,y,1.58],radius=.4,priority=3)
 m.AddCylinder([x,y,0],[x,y,1.6],radius=.17,priority=6)
 for h in (0,1.6):m.AddCylinder([x,y,h-.018],[x,y,h+.018],radius=.255,priority=7)
m.AddBox([-.3,-1.7859,0],[.3,-.4609,0],priority=5)
m.AddBox([-.095,-1.1234,0],[.095,.0266 if old else -.4,0],priority=5)
if old:via(0,.0266,False)
else:
 m.AddPolygon([[-.0672,-.4672,-.3328,.0672],[-.4672,-.0672,.0672,-.3328]],'z',0,priority=5)
 via(-.4,0,False)
 via(.3,0,True)
# Ideal local reference feed, same return distance in both designs.
m.AddBox([-.1,-2.3,-.4],[.1,-2.1,.1],priority=8)
m.AddBox([-.1,-1.2,-.4],[.1,-1,0],priority=8)
fd.AddLumpedPort(1,25,[0,-2.2,-.4],[0,-1.1,-.4],'y',excite=1,priority=10)
fd.Write2XML(str(out/'model.xml'))
