import pcbnew as k,math,zipfile
from collections import Counter
b=k.LoadBoard("sg32.kicad_pcb")
old=k.LoadBoard("../route9/sg32.kicad_pcb")
def copper(b):
 return Counter((t.GetNetname(),t.GetLayer(),str(t.GetStart()),str(t.GetEnd()),(t.GetDrillValue(),t.GetWidth(k.F_Cu)) if isinstance(t,k.PCB_VIA) else t.GetWidth()) for t in b.GetTracks())
assert copper(b)==copper(old)
print('Unchanged tracks and vias',len(b.GetTracks()))
assert all(t.GetDrillValue()==300000 and t.GetWidth(k.F_Cu)==510000 for t in b.GetTracks() if isinstance(t,k.PCB_VIA))
assert sorted((f.GetReference(),str(f.GetPosition()),f.GetOrientationDegrees()) for f in b.GetFootprints() if not f.GetReference().startswith('H'))==sorted((f.GetReference(),str(f.GetPosition()),f.GetOrientationDegrees()) for f in old.GetFootprints() if not f.GetReference().startswith('H'))
z=zipfile.ZipFile('SG32-M3.zip')
s=z.read(next(n for n in z.namelist() if 'NPTH' in n)).decode().splitlines()
assert 'T3C3.300' in s and len([i for i in s if i.startswith("X")])==8
for i in range(1,5):
 p=b.FindFootprintByReference('H'+str(i)).GetPosition()
 x,y=p.x/1e6-100,110-p.y/1e6
 assert f'X{x:.2f}Y{y:.2f}' in s[s.index("T3"):]
 via=min(math.hypot(t.GetPosition().x-p.x,t.GetPosition().y-p.y)/1e6-.255 for t in b.GetTracks() if isinstance(t,k.PCB_VIA))
 print(i,round(x,2),round(y,2),'via edge from axis',round(via,4),'clearance from R3.16',round(via-3.16,4))
 assert via>=3.16
exec(open('../route9/grounds.py').read())
