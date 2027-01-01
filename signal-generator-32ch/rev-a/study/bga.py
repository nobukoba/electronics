"""Local SG32 two-pair escape coupon. All coordinates in mm."""
from pathlib import Path
import os,sys,json
import numpy as np
from openEMS import openEMS
from CSXCAD import ContinuousStructure
root=Path(__file__).resolve().parent
case=sys.argv[1]
assert case in ['both','single','fine','quiet']
fine=case in ('fine','quiet')
d=root/'work'/case
d.mkdir(parents=True,exist_ok=True)
os.chdir(d)
geo=json.loads((root.parent/'pcb/geometry.json').read_text())
copper=json.loads((root.parent/'design/copper.json').read_text())
tracks=copper['tracks']+json.loads((root.parent/'design/rails.json').read_text())
fd=openEMS(NrTS=13500 if fine else 10800,EndCriteria=1e-5,OverSampling=10)
fd.SetGaussExcite(0,10e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
grid=cs.GetGrid();grid.SetDeltaUnit(.001)
for axis,x,y in [('x',48.8,52.8),('y',25.2,28.4)]:
    a=np.linspace(x,y,round((y-x)*(30 if fine else 20))+1)
    pad=np.cumsum([.06,.09,.14,.22,.34,.5,.75,1,1.5])
    grid.AddLine(axis,np.round(np.r_[x-pad[::-1],a,y+pad],7))
z=[0,.05,.1,.18,.3,.44,.56,.66,.73,.785,.84,.91,1,1.12,1.26,1.38,1.45,1.5,1.55,1.6]
tail=np.array([.06,.15,.29,.51,.85,1.35,2.1,3.1,4.6])
grid.AddLine('z',np.round(np.r_[-tail[::-1],z,1.6+tail],6))
fr=cs.AddMaterial('board',epsilon=4.2,kappa=.01)
cu=cs.AddMetal('copper')
fr.AddBox([43,19,0],[59,35,1.6],priority=1)
for h in [.1,.73,1.5]:cu.AddBox([43,19,h],[59,35,h],priority=2)
for n,x,y,_,_,t,r in tracks:
    if t=='via' and 48.7<=x<=52.85 and 25.15<=y<=28.45:
        if n!='GND':
            fr.AddCylinder([x,y,0],[x,y,1.6],radius=r+.2,priority=3)
        else:
            cu.AddCylinder([x,y,0],[x,y,1.6],radius=r,priority=4)
def land(x,y,h):
    cu.AddCylinder([x,y,h-.01],[x,y,h+.01],radius=.2,priority=6)
def seg(p,q,w,h):
    a,b=np.array(p),np.array(q)
    normal=(b-a)[::-1]*np.array([1,-1])*.5*w/np.linalg.norm(b-a)
    cu.AddPolygon(np.array([a+normal,b+normal,b-normal,a-normal]).T,'z',h,priority=7)
for j,n in enumerate(['CH00_P','CH00_N','CH01_P','CH01_N']):
    trace=geo[n]
    _,p,v,w,_=trace[0]
    assert trace[1][0]=='via' and trace[1][1]==v
    land(*p,0);seg(p,v,w,0)
    x,y=v
    cu.AddCylinder([x,y,0],[x,y,1.6],radius=.1,priority=5)
    h,ref=(1.6,1.5) if trace[2][0]=='B.Cu' else (.84,.73)
    for z0 in set([0,1.6,h]):land(x,y,z0)
    xend=52.3 if j<2 else 52.6
    for layer,a,b,w,_ in trace[2:]:
        if b[0]>=xend:
            assert a[1]==b[1] and a[0]<xend
            end=[xend,b[1]]
            seg(a,end,w,h)
            break
        seg(a,b,w,h)
    else:raise ValueError(n)
    active=j<2 or case in ('both','fine')
    fd.AddLumpedPort(j+1,50,[*p,.1],[*p,0],'z',excite=(-1)**j if active else 0,priority=10)
    fd.AddLumpedPort(j+5,50,[*end,ref],[*end,h],'z',excite=0,priority=10)
fd.Write2XML(str(d/'model.xml'))

