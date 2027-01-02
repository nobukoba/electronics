import pcbnew as k,csv,sys,math
sys.path.insert(0,'../filter')
from reroute import pos,xy
b=k.LoadBoard('../route6/sg32.kicad_pcb')
moves={}
def put(ref,x,y,rot=0):
 f=b.FindFootprintByReference(ref)
 u,v=xy(f.GetPosition())
 moves[ref]=(x-u,y-v,rot)
 f.SetOrientationDegrees(f.GetOrientationDegrees()+rot)
 f.SetPosition(pos((x,y)))
from pathlib import Path


def edit(s):return ''.join(t.replace('USBLC6-2SC6','USBLC6-2P6').replace('Package_TO_SOT_SMD:SOT-23-6','SG32:SOT-666').replace('C7519','C15999') if 'USBLC6-2SC6' in t else t for t in s.splitlines(True))
for file in ['sg32.kicad_sch','SG32.kicad_sym','BOM-without-J1.csv']:
 Path(file).write_text(edit(Path('../route6',file).read_text(encoding='utf-8-sig')),encoding='utf8')
def swap(ref,lib,fp,id):
 global old,f,p
 old=b.FindFootprintByReference(ref)
 f=k.FootprintLoad(str(lib),fp)
 f.SetFPID(k.LIB_ID(id,fp))
 f.SetReference(ref);f.SetValue('USBLC6-2P6' if ref=='D1' else old.GetValue())
 f.SetPath(old.GetPath());f.SetPosition(old.GetPosition());f.SetOrientation(old.GetOrientation())
 f.Reference().SetLayer(k.F_Fab);f.Value().SetVisible(False)
 for p in f.Pads():p.SetNet(old.FindPadByNumber(p.GetNumber()).GetNet())
 b.Remove(old);b.Add(f);f.thisown=False
lib=Path('SG32.pretty').resolve()
baseline=Path(sys.executable).parent.parent/'share/kicad/footprints/Package_TO_SOT_SMD.pretty/SOT-666.kicad_mod'
(lib/'SOT-666.kicad_mod').write_text(baseline.read_text(encoding='utf8').replace('(width 0.12)','(width 0.16)'),encoding='utf8')
swap('D1',lib,'SOT-666','SG32')
pj='SG32.pretty/PJ-102AH_Rear.kicad_mod'
Path(pj).write_text(Path('../route6',pj).read_text().replace(' 8.2)',' 7.78)'))
for g in b.FindFootprintByReference('J3').GraphicalItems():
 if g.GetLayer()!=k.F_CrtYd:continue
 for a,fn in [(g.GetStart(),g.SetStart),(g.GetEnd(),g.SetEnd)]:
  if xy(a)[1]==16:fn(pos((xy(a)[0],15.58)))
put('J2',29.90,4.675)
put('J3',13.70,8.2)
put('D1',29.45,10.59)
def path(net,w,*pts,l='F'):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetNet(b.FindNet('/'+net));t.SetWidth(round(w*1e6));t.SetLayer(b.GetLayerID(l+'.Cu'))
  t.SetStart(pos(a));t.SetEnd(pos(c))
  d=pos(a)-pos(c)
  assert not d.x or not d.y or abs(d.x)==abs(d.y),(a,c)
  b.Add(t)
def change(n,p):
 x,y=p
 if (x,y)==(35.1524,7.1074):return 35.5524,6.95
 if n=='VBUS' and (x,y)==(27.3,5.5):return 26.8,5.5
 if n=='VBUS' and (x,y)==(27.7,5.9):return 27.7,6.4
 if n=='RAW5' and y==14.3:return (x+.4 if x<10 else x,14.7)
 if n in ('CCA','CCB') and y!=4:
  if x==35.657472:x-=.46
  if x==23.836428:x+=.46
  return x,y+.46
 if n=='GND' and y==7.895 or n=='VBUS' and 27<=x<=32.3 and 7<y<=9.44 or n in ('USB_N','USB_P') and y<=9.26:return x,y+.46
 return p
for t in list(b.GetTracks()):
 n=t.GetNetname()[1:]
 a,c=xy(t.GetStart()),xy(t.GetEnd())
 if isinstance(t,k.PCB_VIA):
  pt={(29.8,10.7):(29.45,12.30),(29.1,10.7):(29.45,10.59)}.get(a,change(n,a))
  t.SetPosition(pos(pt));continue
 if c==(35.1524,7.1074):
  path('GND',.19,a,(35.5524,7.5074),(35.5524,6.95));b.Remove(t);continue
 if n in ('REF12K','FT_TDI') and a[1]==c[1]==12.7:
  path(n,.125,a,(28.25,12.7),(28.4,12.85),(30.05,12.85),(30.2,12.7),c,l=b.GetLayerName(t.GetLayer()).split('.')[0]);b.Remove(t);continue
 if (n in ('USB_N','USB_P') and max(a[1],c[1])>8.6 or n=='VBUS' and max(a[1],c[1])>9.44 and a[0]>27 or n=='GND' and 29<=a[0]<=29.5 and 9<a[1]<11):
  b.Remove(t);continue
 t.SetStart(pos(change(n,a)));t.SetEnd(pos(change(n,c)))
path('GND',.16,(29.45,9.665),(29.45,10.59))
path('VBUS',.16,(29.45,11.515),(29.45,12.30))
path('VBUS',.16,(27.78,9.90),(29.45,11.57),(29.45,12.30),l='In3')
path('USB_P',.125,(29.15,8.94),(28.9125,9.1775),(28.9125,12.565),(29.0352,12.6877),(29.0352,13.8194))
path('USB_N',.125,(30.65,8.355),(30.65,9.06),(29.9875,9.7225))
path('USB_N',.125,(29.65,8.92),(29.9875,9.2575),(29.9875,9.7225),(29.9875,12.565),(29.5352,13.0173),(29.5352,13.8194))
# C15999 pin 1 upper left at 180 in JLCDFM. Upper right required.
moves['D1']=(*moves['D1'][:2],-90)
k.SaveBoard('sg32.kicad_pcb',b)
with open('../route6/CPL-FIT50.csv') as f,open('CPL-FIT50.csv','w',newline='') as g:
 rows=csv.reader(f);w=csv.writer(g)
 for row in rows:
  if row[0] in moves:
   dx,dy,r=moves[row[0]]
   for i,v in [(1,dx),(2,-dy),(4,r)]:row[i]=str(round((float(row[i])+v)%(360 if i==4 else 1000),6))
  w.writerow(row)
