"""3 MMCX launch approximations. Local origin = CH8 signal pin. mm."""
from pathlib import Path
import sys,numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
mode=sys.argv[2]; fine=mode=='fine'
src=int(sys.argv[1]);assert 1<=src<=6
path=Path(mode+str(src)).resolve();path.mkdir(exist_ok=True)
fd=openEMS(NrTS=20000,EndCriteria=1e-6,OverSampling=8)
fd.SetGaussExcite(3e9,3e9);fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs);g=cs.GetGrid();g.SetDeltaUnit(.001)
def axis(d,v):
 a=np.unique(np.round(v,5))
 if fine:a=np.sort(np.r_[a,(.5*(a[1:]+a[:-1]))[np.diff(a)>.65]])
 ext=np.array([1,2.5,4.5,7,10,14,18,22,26,30,34,38,42,46])
 a=np.r_[a[0]-ext[::-1],a,a[-1]+ext]
 print(d,len(a),np.min(np.diff(a)));g.AddLine(d,a)
centers=[round(i*6.6,3) for i in range(-1,2)]
axis('x',[x+s*r for x in centers for s in (-1,1) for r in (0,.085,.3,.7,.9,1.05,1.25,1.55,1.85,2.4,2.8,3.1,3.3)]+[-19,19])
axis('y',[-10,-8,-6,-5,-4.65,-4.2,-3.57,-3.35,-2.8,-2.45,-1.95,-1.25,-.9,-.7,-.3,0,.3,.55,.9,1.25,1.75,2.7,3.3,4,4.8,5.6,6.3,8])
axis('z',[-7.6,-5,-4,-2.8,-1.6,-1.5,-.85,-.7,-.1,0,.25,.65,.95,1.2,1.7,1.95,2.25,2.55,3.05,3.3,3.75,4,4.6,5.3,6.3,6.5,7,9,11.6,14.2])
pec=cs.AddMetal('Cu');fr=cs.AddMaterial('FR4',epsilon=4.2,kappa=.00467)
pt=cs.AddMaterial('PTFE',epsilon=2.1);pa=cs.AddMaterial('PA12',epsilon=3,kappa=.002)
air=cs.AddMaterial('clearance',epsilon=1)
def box(m,p,*a):m.AddBox(start=a[:3],stop=a[3:],priority=p)
def cyl(m,p,x,y,z,Z,r):m.AddCylinder(start=[x,y,z],stop=[x,y,Z],radius=r,priority=p)
box(fr,2,-19,-10,-1.6,19,2.7,0)
for z in [-.1,-1.5]:box(pec,4,-19,-10,z,19,2.7,z)
# PA12 enclosure, solid roof and floor; cable slot and top beam.
box(pa,1,-19,-10,-7.6,19,6.3,-5)
box(pa,1,-19,-10,11.6,19,6.3,14.2)
box(pa,1,-19,3.3,-5,19,6.3,11.6)
box(air,3,-19,3.3,-1.6,19,6.3,6.3)
box(pa,1,-19,.7,6.5,19,3.6,11.6)
ports=[]
def port(a,b):
 i=len(ports)+1;ports.append(fd.AddLumpedPort(i,50,a,b,'z' if a[2]!=b[2] else 'x',excite=int(i==src),priority=30))
# Top return and inter-channel through stitches in launch area
for x in [round(a+3.3,3) for a in centers[:-1]]:
 box(pec,7,x-.5,-4.65,0,x+.5,.55,0)
 for y in (-4.2,-3.35,-1.95,-1.15,.55):
    box(pec,10,x-.2,y-.2,-1.6,x+.2,y+.2,0)
for x in centers:
 # THT barrel, antipad, four ground pins. Coax internals are approximate.
 box(fr,6,x-.9,-.9,-1.6,x+.9,.9,0)
 box(pec,10,x-.085,-3.57,0,x+.085,0,0)
 for z in [0,-1.6]:cyl(pec,10,x,0,z,z+.001,.7)
 box(pec,7,x-1.8,-1.8,.25,x+1.8,1.8,4)
 box(pec,7,x-1.75,1.7,.5,x+1.75,4.8,4)
 for j in [-1,1]:
    for y in [-1.25,1.25]:
        cyl(pec,10,x+j*1.25,y,-2.8,.65,.4)
 box(pt,8,x-1.05,-1.05,.25,x+1.05,1.05,2.25)
 box(pt,8,x-1.05,-1.05,1.2,x+1.05,4.8,3.3)
 cyl(pec,11,x,0,-2.8,2.55,.35)
 box(pec,11,x-.3,-.3,1.95,x+.3,4.8,2.55)
 port([x,-3.57,-.1],[x,-3.57,0]);port([x-1.05,4.8,2.25],[x-.3,4.8,2.25])
cs.Write2XML(str(path/'model.xml'))
fd.Run(str(path),numThreads=5)
f=np.arange(1,601)*1e7
for p in ports:p.CalcPort(str(path),f)
S=np.array([p.uf_ref/ports[src-1].uf_inc for p in ports])
assert np.isfinite(S).all()
np.savez(str(path/"result.npz"),freq=f,S=S)
print(20*np.log10(abs(S[:,99])),np.max(np.sum(abs(S)**2,axis=0)))








