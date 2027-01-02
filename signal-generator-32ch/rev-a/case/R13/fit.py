import pcbnew as k,math
from itertools import product
b=k.LoadBoard('../../jlcpcba/fit50/power/route9/sg32.kicad_pcb')
def gap(obj,x,y):
 r=obj.GetBoundingBox()
 return math.hypot(max(0,r.GetLeft()/1e6-x,x-r.GetRight()/1e6),max(0,r.GetTop()/1e6-y,y-r.GetBottom()/1e6))-2.40
print('M2 length; minimum head recess, nut recess, tip recess, tip beyond nut, usable thread across nut (mm)')
for L in (25,28,30,32):
 data=[]
 for h,r,l,d,t in product((31.25,31.75),(.30,.70),(L-.4,L+.2),(4.05,4.35),(1.45,1.6)):
  tip=h-r-l
  data.append((r,d-t,tip,d-t-tip,max(0,min(t,d-tip-.4))))
 mins=[round(min(col),4) for col in zip(*data)]
 print(L,*mins)
 if L==30:assert min(mins)>.29 and mins[-1]>=1.45
for name in ('H1','H2','H3','H4'):
 h=b.FindFootprintByReference(name).GetPosition()
 x,y=h.x/1e6,h.y/1e6
 pads=[];fab=[]
 for f in b.GetFootprints():
  ref=f.GetReference()
  if ref.startswith('H'):continue
  pads.extend((round(gap(p,x,y),4),ref,p.GetNumber()) for p in f.Pads())
  fab.extend((round(gap(p,x,y),4),ref) for p in f.GraphicalItems() if p.GetLayer()==k.F_Fab and isinstance(p,k.PCB_SHAPE))
 print(name,x-100,110-y,'nominal min gap (bounding boxes) pad',min(pads),'fab',min(fab))
 assert min(pads)[0]>.25 and min(fab)[0]>.25
print('Stock board range 1.5384 +/-10%: nominal total shims',1.80-1.5384*1.1,1.8-1.5384*.9)

