import pcbnew as k,csv,sys,math
sys.path.insert(0,'../filter')
from reroute import pos,xy
b=k.LoadBoard('../route5/sg32.kicad_pcb')
moves={}
def put(ref,x,y,rot=0):
 f=b.FindFootprintByReference(ref)
 u,v=xy(f.GetPosition())
 moves[ref]=(x-u,y-v,rot)
 f.SetOrientationDegrees(f.GetOrientationDegrees()+rot)
 f.SetPosition(pos((x,y)))
put('J2',29.90,4.215)
put('D1',29.5,10.7141)
put('J3',13.70,7.8)
put('U4',11.47,17.96)
put('C77',8.26,17.55,-90)
put('R20',14.45,17.64,90)
put('R19',16.33,17.64,-90)
put('C8',15.08,19.95)
put('C9',13.67,21.90)
put('L1',9.2694,21.925)
put("R23",13.44,23.70,180)
put("L4",4.9208,14.8799)
put('C41',20.2475,11.1067)
put('R22',16.55,24.0)
from pathlib import Path
lib='SG32.pretty/USB4105_SG32.kicad_mod'
Path(lib).write_text((Path('../route5')/lib).read_text().replace('-5.32 -4.76','-5.07 -4.39').replace('5.32 4.18','5.07 4.18'))
for g in b.FindFootprintByReference('J2').GraphicalItems():
 if g.GetLayer()==k.F_CrtYd:g.SetStart(pos((34.97,8.605)));g.SetEnd(pos((24.83,.035)))
def path(net,w,*pts,l='F'):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetNet(b.FindNet('/'+net));t.SetWidth(round(w*1e6));t.SetLayer(b.GetLayerID(l+'.Cu'))
  t.SetStart(pos(a));t.SetEnd(pos(c))
  d=pos(a)-pos(c)
  assert not d.x or not d.y or abs(d.x)==abs(d.y),(a,c)
  b.Add(t)
via={(2.2,15.0464):(2.15,14.39),(19.3725,10.3567):(21.78,10.3492),(17.413,24):(18.275,24),(10.125,12.48):(8.26,19.29),(11.725,12.48):(15.39,18.465),(8.7125,16.0051):(9.205,17.96),(16.445,16.96):(16.825,19.91),(15.62,19.7):(15.62,22.05),(13.945,17.96):(13.25,19.84),(17.575,13.45):(17.35,18.465),(12.72,20.95):(12.24,20.58),(26.9,8.4):(27.3,8.94),(31.9,8.4):(32.3,8.94),(27.7,8.9):(27.78,9.44),(29.8,10.6):(29.8,10.7),(29.1,10.6):(29.1,10.7),(8.5117,23.4161):(15.03,25.015)}
for t in list(b.GetTracks()):
 n=t.GetNetname()[1:];a,c=xy(t.GetStart()),xy(t.GetEnd());x,y=a
 l=b.GetLayerName(t.GetLayer())
 if isinstance(t,k.PCB_VIA):
  if a in via:t.SetPosition(pos(via[a]))
  continue
 if n=='EXT5' and x==5.56:
  b.Remove(t);continue
 if n in ('USB_N','USB_P') and min(y,c[1])<9 or n=='VBUS' and x==27.319998 and y>8 or n=='VBUS' and x==27.7 and y<9 or n=='VBUS' and x==24.5:
  b.Remove(t);continue
 if (n in ('FB1','SW1') or n=='PG1' and x>9 and (y<=24.1 or y==25.230998) or n=='FB2' or n=='1V8' and 16<x<18 and y==24 or n=='USB3V3' and 9.29<y<12 and x>18.6 and x<21 or n=='GND' and x==9.4117 or n=='RAW5' and t.GetWidth()==650000 or n=='SOFT5' and x==6.3 or n=='GND' and 7<x<17 and 11<y<22 or n=='1V0' and x<17.8 and y<21 and (x!=17.5) or n=='EXT5' and (8<x<15 and y<19 or a==(5.61,17.96))):
  b.Remove(t);continue
 if n=='VBUS' and l=='In3.Cu' and y!=8.4:
  b.Remove(t);continue
 def change(pt):
  if pt==(2.2,15.0464):return 1.4936,15.0464
  if n=='GND' and 19<=pt[0]<=20.2 and 10<pt[1]<11.2:return (21.78,10.3492) if pt[0]<20 else (21.0225,11.1067)
  if n=='USB_N' and pt[1]==8.36:return (30.12 if pt[0]==29.82 else pt[0]),8.649
  if n=='USB_N' and pt[1]==8.098498:return pt[0],8.387498
  if n=='USB_N' and pt[1]==7.93:return pt[0],8.519
  if n=='USB_N' and pt[1]==8.13:return pt[0],8.719
  if n=='USB_N' and pt[1]==12.085:return pt[0],12.148
  if n=='USB_N' and pt[1]==12.9998:return pt[0],13.0628
  u,v=pt
  if n=='EXT5' and u==3.8008:return u-.23,v-(.23 if v>16 else 0)
  if n=='EXT5' and u==2.1443:return u-.23,v
  if n=='EXT5' and u==5.56:return u,v
  if n in ('USB_P','USB_N') and v<=11.7516:return u,v+(.38 if v<9 else .10)
  if n in ('CCA','CCB') and 25<u<34:return u+.4,v+(.54 if v==7.355 else 0)
  if n=='GND' and v==7.355:return u+.4,v+.54
  if n=='GND' and 29<=u<=29.5 and v<11:return u,v+.1
  if n=='VBUS' and u>=26.9 and v<9:return u+.4,v+(.54 if v>=7.2 else 0)
  if n=='VBUS' and v>=10 and u>=29:return u,v+.1
  return pt
 t.SetStart(pos(change(a)));t.SetEnd(pos(change(c)))
path('EXT5',.38,(5.56,18.01),(4.60541,18.96459))
path('USB3V3',.16,(20.8,9.3),(20.8,9.85),(19.552095,11.097905),(19.4725,11.097905),(18.6,11.097905))
path('VBUS',.16,(27.78,9.44),(28.41,10.07),(29.17,10.07),(29.8,10.7),l='In3')
path('GND',.32,(9.84,17.96),(9.205,17.96))
path('GND',.38,(1.4936,15.0464),(2.15,14.39))
path('RAW5',.72,(5.89067,11.70317),(5.89067,12.1),(8.09067,14.3),(13.70,14.3),l='B')
path('SOFT5',.6,(6.3,13.45),(6.3,16.775),(8.26,16.775))
for a,c in [((8.26,18.325),(8.26,19.29)),((10.3325,17.96),(9.84,17.96)),((14.45,18.465),(15.39,18.465)),((15.855,19.91),(16.825,19.91)),((14.62,22.05),(15.62,22.05)),((14.265,23.70),(14.265,24.25))]:path('GND',.35,a,c)
path('GND',.35,(14.265,24.25),(15.03,25.015))
path('USB_N',.125,(29.65,7.895),(29.65,8.46),(30.45,9.26),(30.65,9.06),(30.65,7.895))

path('USB_P',.125,(30.15,7.895),(30.15,7.151502),(29.85,6.851502),(29.45,6.851502),(29.15,7.151502),(29.15,7.895),(29.15,8.48),(28.55,9.08),(28.55,9.5766))
path('VBUS',.16,(24.5,5.5),(27.3,5.5))
path('VBUS',.16,(27.719998,8.649027),(27.719998,9.379998),(27.78,9.44))
path('EXT5',.19,(10.3325,17.01),(11.47,17.01),(11.47,18.91),(12.6075,18.91))
path('EXT5',.5,(12.6075,18.91),(13.25,19.5525),(13.25,19.84),(13.36,19.95),(14.305,19.95))
path('EXT5',.85,(5.61,17.96),(6.81,16.76),(10.17,16.76),(13.25,19.84),(13.945,20.535),(13.945,28.15),l='B')
path('SW1',.52,(10.3325,18.91),(9.78,18.91),(9.78,19.44),(7.9194,21.3006),(7.9194,21.925))
path('FB1',.18,(12.6075,17.01),(14.255,17.01),(14.45,16.815),(16.33,16.815))
path('1V0',.38,(16.33,18.465),(17.35,18.465))
path('1V0',.2,(17.35,18.465),(16.05,19.765),(14.6,19.765),(13.785,20.58),(12.24,20.58),l='In3')
path('1V0',.8,(10.6194,21.90),(12.55,21.90))
path('1V0',.38,(12.55,21.90),(12.24,21.59),(12.24,20.58))
path('1V0',1.25,(12.24,20.58),(12.61,20.95),(17.85,20.95),l='In3')
path('FB2',.145,(12.1375,25.2475),(12.615,24.77),(12.615,23.70),(13.38,22.935),(14.96,22.935),(15.725,23.70),(15.725,24))
path('1V8',.38,(17.375,24),(18.275,24))
path('1V8',.2,(18.275,24),(17.413,24),(14.85,26.563),l='In3')
for a in [(13.745,17.57),(9.21,24.38)]:
 v=k.PCB_VIA(b);v.SetNet(b.FindNet('/PG1'));v.SetPosition(pos(a));v.SetWidth(510000);v.SetDrill(300000);v.SetViaType(k.VIATYPE_THROUGH);v.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(v)
path('PG1',.125,(12.6075,17.96),(13.355,17.96),(13.745,17.57))
path('PG1',.125,(13.745,17.57),(12.56,17.57),(9.21,20.92),(9.21,24.38),l='In3')
path('PG1',.125,(9.21,24.38),(9.62,24.38),(9.9,24.66),(9.9,25.230998))
label=k.PCB_TEXT(b);label.SetText('GND');label.SetPosition(pos((68.785,12.09)));label.SetTextAngle(k.EDA_ANGLE(90,k.DEGREES_T));label.SetLayer(k.F_SilkS);label.SetTextSize(k.VECTOR2I(680000,800000));label.SetTextThickness(160000);b.Add(label)
k.SaveBoard('sg32.kicad_pcb',b)
with open('../route5/CPL-FIT50.csv') as f,open('CPL-FIT50.csv','w',newline='') as g:
 rows=csv.reader(f);w=csv.writer(g)
 for row in rows:
  if row[0] in moves:
   dx,dy,r=moves[row[0]]
   for i,v in [(1,dx),(2,-dy),(4,r)]:row[i]=str(round((float(row[i])+v)%(360 if i==4 else 1000),6))
  w.writerow(row)
