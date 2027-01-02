import pcbnew as k,shutil,json,sys
from pathlib import Path
sys.path.insert(0,'../filter')
from reroute import xy,pos
file='sg32.kicad_pcb'
shutil.copyfile('../filter/'+file,file)
b=k.LoadBoard(file)
F=b.FindFootprintByReference
for r,x,y in [('C73',1.14,8.0854),('R37',1.14,11.1772),('C74',1.25,14.2714),('C72',1.465,20.98),('C55',61.0762,1.25),('C56',67,1.25)]:
 F(r).SetPosition(pos((x,y)))
for r,dx,dy in [('U11',.1,0),('C76',.10,0),('C75',.06,0),('U9',0,.24),('TP1',-25.635,16.7324)]:
 f=F(r);x,y=xy(f.GetPosition());f.SetPosition(pos((x+dx,y+dy)))
for p in F('J2').Pads():
 if not p.GetNumber():p.SetPosition(pos((xy(p.GetPosition())[0],6.245)))
 if p.GetNumber() in ('A1','B12','B1','A12'):
  p.SetPosition(pos((xy(p.GetPosition())[0],7.395)))
for t in list(b.GetTracks()):
 def change(p):
  x,y=xy(p)
  if x==6.2275:return pos((6.3275,y))
  if x in (1.025,1.03):return pos((1.14,y))
  if x==1.2:return pos((1.14 if y==13.4964 else 1.25,y))
  if x==2.8025:return pos((2.9025,y))
  if x==3.43:return pos((3.53,y))
  if x==5.56 and y>19:return pos((5.62,y))
  if x==1.31:return pos((1.465,y))
  if x==2.03:return pos((2.13,y))
  if x==5.0422:return pos((5.1422,y))
  if (x,y)==(1.6,10.9222):return pos((1.74,10.9522))
  if x==1.6 and y==11.17:return pos((1.74,y))
  return p
 if isinstance(t,k.PCB_VIA):t.SetPosition(change(t.GetPosition()))
 else:t.SetStart(change(t.GetStart()));t.SetEnd(change(t.GetEnd()))
def wire(n,w,*pts):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetNet(b.FindNet('/'+n));t.SetLayer(k.F_Cu);t.SetWidth(round(w*1e6))
  t.SetStart(pos(a));t.SetEnd(pos(c));b.Add(t)
wire('USB_P',.125,(29.75,7.355),(29.75,6.65),(29.45,6.35),(29.05,6.35),(28.75,6.65),(28.75,7.355),(28.75,8.2),(28.55,8.4),(28.55,9.4766),(28.55,11.7516),(28.55,12.3),(29.0352,12.7852),(29.0352,13.8194))
wire('USB_N',.125,(29.25,7.355),(29.25,8.06),(29.55,8.36),(29.82,8.36),(30.25,7.93))
wire('USB_N',.125,(30.25,7.93),(30.45,8.13),(30.45,9.4766),(30.45,11.7516),(30.45,12.085),(29.5352,12.9998),(29.5352,13.8194))
wire('GND',.25,(26.3,7.355),(25.18,7.355))
wire('GND',.25,(32.7,7.355),(33.82,7.355))
wire('CCA',.17,(30.75,7.355),(30.75,5.7),(31.95,4.5),(35.6689,4.5),(36.1689,4))
wire('CCB',.17,(27.75,7.355),(27.75,5.7),(26.55,4.5),(23.825,4.5),(23.325,4))
if '--base' not in sys.argv:
 for a,c,w in json.loads(Path('stitch.json').read_text()):
  t=k.PCB_VIA(b);t.SetNet(b.FindNet('/GND'));t.SetPosition(pos(c));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
  wire('GND',w,a,c)
 wire('GND',.19,(53.5,26.9),(54,26.4))
 wire('GND',.19,(56.5,27.9),(56,27.4))
 wire('GND',.17,(51.5,26.9),(52,26.4),(53,26.4))
 wire('GND',.17,(52.5,28.9),(52,28.4),(50,28.4))
 wire('GND',.19,(27.5352,13.8194),(28.0352,13.8194))
 wire('GND',.19,(23.1102,19.7444),(21.7302,19.7444),(21.1605,19.1747))
 wire('GND',.19,(38.6186,11.4728),(38.6186,10.5412),(39.4524,9.7074))
 wire('2V5',.19,(42,25.25),(41.41254,25.83746),(41.41254,28.44009))
g={f.GetReference():k.SHAPE_POLY_SET(f.GetCourtyard(k.F_CrtYd)) for f in b.GetFootprints()}
print('courtyard',[(n,m) for n in g for m in g if n<m and g[n].Collide(g[m],0)])
k.SaveBoard(file,b)
