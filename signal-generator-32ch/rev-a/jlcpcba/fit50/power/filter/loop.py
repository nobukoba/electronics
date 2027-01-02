"""C62 local loop, openEMS. Millimetres, origin at the pad pair midpoint."""
import os,sys
from pathlib import Path
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
case=sys.argv[1]
step=float(case.split('_')[1])
dual=case.startswith('pair')
out=Path('work',case).resolve()
out.mkdir(exist_ok=True,parents=True)
os.chdir(out)
low=case.endswith('_lf')
fd=openEMS(NrTS=17000 if low else 6500,EndCriteria=1e-5,OverSampling=10)
fd.SetGaussExcite(0,4e9 if low else 15e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
grid=cs.GetGrid();grid.SetDeltaUnit(.001)
tail=np.cumsum([step*1.3,step*1.6,step*2.1,.28,.38,.5,.7,1,1.4,2,2.8])
for dim,width in [('x',3.9),('y',1.8)]:
 core=np.arange(-round(width/step),round(width/step)+1)*step
 grid.AddLine(dim,np.round(np.r_[core[0]-tail[::-1],core,core[-1]+tail],7))
z=[0,.1,.25,.4,.55,.7,.84,.98,1.11,1.25,1.4,1.5,1.6]
if step<.09:z=sorted(z+[(a+b)/2 for a,b in zip(z,z[1:]) if b-a>.12])
grid.AddLine('z',np.round(np.r_[-.4-tail[::-1],-.4,-.3,-.2,-.1,z,1.6+tail],7))
fr=cs.AddMaterial('FR4',epsilon=4.2,kappa=.01)
m=cs.AddMetal('PEC')
fr.AddBox([-16,-16,0],[16,16,1.6],priority=1)
for h in [.1,.7,1.5]:m.AddBox([-16,-16,h],[16,16,h],priority=2)
def via(x,y,power):
 if power:fr.AddCylinder([x,y,.02],[x,y,1.58],radius=.4,priority=3)
 m.AddCylinder([x,y,0],[x,y,1.6],radius=.17,priority=6)
 for h in [0,1.6]:m.AddCylinder([x,y,h-.02],[x,y,h+.02],radius=.255,priority=7)
def strip(a,b,w,h):
 x,y=a;u,v=b;d=np.hypot(u-x,v-y);i=(v-y)*w/(2*d);j=(x-u)*w/(2*d)
 m.AddPolygon([[x-i,u-i,u+i,x+i],[y-j,v-j,v+j,y+j]],'z',h,priority=5)
for side in (-1,1):
 m.AddBox([side*.9,-1.35,0],[side*2.05,1.35,0],priority=5)
 x=side*1.5
 m.AddBox([x-.15,-.15,-.4],[x+.15,.15,0],priority=8)
strip((-1.475,0),(-.375,0),.38,0);via(-.375,0,False)
strip((1.475,0),(2.575,0),.38,0);via(2.575,0,True)
strip((.41254,.44009),(.85263,0),.65,.98)
strip((.85263,0),(2.575,0),.65,.98)
if dual:
 strip((-1.475,0),(-2.575,0),.38,0);via(-2.575,0,False)
 strip((1.475,0),(.85263,0),.38,0);strip((.85263,0),(.41254,.44009),.38,0);via(.41254,.44009,True)
# Same artificial short from In3 power exit to reference planes in both tests.
strip((2.575,0),(3.45,.225),.65,.98)
via(3.45,.225,False)
fd.AddLumpedPort(1,25,[-1.5,0,-.4],[1.5,0,-.4],'x',excite=1,priority=10)
fd.Write2XML(str(out/'model.xml'))
