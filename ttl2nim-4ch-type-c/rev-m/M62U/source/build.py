from pathlib import Path
import zipfile,csv,re,uuid
import pcbnew as k
with zipfile.ZipFile('../M62T/M62T-KiCad.zip') as z:
 for f in z.namelist():
  p=Path('KiCad',f.replace('M62T','M62U'));p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(f).replace(b'M62T',b'M62U'))
p=Path('KiCad/M62U.kicad_sch')
s=p.read_text(encoding='utf8')
def num(v):return ('%.5f'%v).rstrip('0').rstrip('.')
def uid(t):return str(uuid.uuid5(uuid.NAMESPACE_URL,'M62U'+t))
def first(prefix):return next(l for l in s.splitlines() if l.startswith(prefix))
template=next(l for l in s.splitlines() if '"Reference" "R7"' in l)
label=first('(label "Q1"')
def clone(l,ref):return re.sub(r'\(uuid ([\w-]+)\)',lambda m:'(uuid '+uid(m[1]+ref)+')',l)
def move(l,x,y):return re.sub(r'\(at ([\d.]+) ([\d.]+) ',lambda m:f'(at {num(float(m[1])+x)} {num(float(m[2])+y)} ',l)
def wire(l,x,x2,y):
 v=f'(wire(pts(xy {num(x)} {num(y)})(xy {num(x2)} {num(y)}))'
 return clone(v+l[l.index('(stroke'):],v)
def lab(n,x,y):return clone(move(label.replace('"Q1"','"'+n+'"'),x-119.38,y-57.15),n+str(x))
ids={};names=[]
for j in range(1,5):
 for typ,x1,x2,y,x,a in [('C',104.775,113.665,49.53,109.22,96.52),('P',160.655,177.165,52.07,166.37,171.45),('N',181.61,215.265,64.135,207.01,189.23)]:
  y+=19.685*(j-1);n='V'+typ+str(j);r='R'+str(81+3*(j-1)+'CPN'.index(typ));names.append(r)
  sym=clone(move(template.replace('"R7"','"'+r+'"'),x-153.035,y-33.655),r)
  if typ=='P':
   sym=sym.replace('(at '+num(x)+' '+num(y-2.794)+' ', '(at '+num(x)+' '+num(y+1.85)+' ')
  ids[r]=re.search(r'\(uuid ([\w-]+)',sym)[1]
  l=first(f'(wire(pts(xy {num(x1)} {num(y)})(xy {num(x2)} {num(y)})')
  s=s.replace(l,'\n'.join([sym,wire(l,x1,x-3.81,y),wire(l,x+3.81,x2,y),lab(n,a,y)]))
  if typ=='N':
   l=first(f'(wire(pts(xy 215.265 {num(y)})(xy 221.615 ')
   s=s.replace(l,wire(l,216.535,221.615,y)+'\n'+lab(n,216.535,y))
  if typ!='C':
   v='VAMP' if typ=='P' else 'VNEG'
   s='\n'.join(l for l in s.splitlines() if not l.startswith('(text "'+v+'"(exclude_from_sim no)(at '+('165.1 ' if typ=='P' else '209.55 ')))+'\n'
p.write_text(s,encoding='utf8')
p=p.with_suffix('.kicad_pcb').resolve();p.write_bytes(p.read_bytes().replace(b'Jan. 2, 2027',b'Jan. 3, 2027'))
b=k.LoadBoard(str(p))
def pt(x,y):return k.VECTOR2I(round((x+87.125)*1e6),round((y+46.5)*1e6))
def xy(a):return round(a.x/1e6-87.125,5),round(a.y/1e6-46.5,5)
def code(n):return b.FindNet(n if n=='GND' else '/'+n).GetNetCode()
def via(n,x,y):
 v=k.PCB_VIA(b);v.SetPosition(pt(x,y));v.SetWidth(620000);v.SetDrill(300000);v.SetNetCode(code(n));b.Add(v)
def trace(n,*pts,w=.52):
 for a,c in zip(pts,pts[1:]):
  assert abs(a[0]-c[0])<1e-5 or abs(a[1]-c[1])<1e-5 or abs(abs(a[0]-c[0])-abs(a[1]-c[1]))<1e-5,(a,c)
  t=k.PCB_TRACK(b);t.SetStart(pt(*a));t.SetEnd(pt(*c));t.SetWidth(round(w*1e6));t.SetLayer(0);t.SetNetCode(code(n));b.Add(t)
def zone(n,x,y,X,Y,layer):
 z=k.ZONE(b);l=k.LSET();l.AddLayer(layer);z.SetLayerSet(l);z.SetLocalClearance(250000);z.SetMinThickness(200000);z.SetAssignedPriority(12);z.SetPadConnection(k.ZONE_CONNECTION_NONE if layer==0 else k.ZONE_CONNECTION_FULL);o=z.Outline();o.NewOutline()
 for a,c in [(x,y),(X,y),(X,Y),(x,Y)]:
  v=pt(a,c);o.Append(v.x,v.y)
 b.Add(z);z.SetNetCode(code(n))
placed={}
def place(r,x,y,d,nn=None):
 if nn:
  f=k.Cast_to_FOOTPRINT(b.FindFootprintByReference('R7').Duplicate(False));f.SetReference(r);f.SetPath(k.KIID_PATH('/'+ids[r]));b.Add(f)
  for pad in f.Pads():pad.SetNetCode(code(nn[int(pad.GetNumber())-1]))
 else:f=b.FindFootprintByReference(r)
 f.SetOrientationDegrees(d);f.SetPosition(pt(x,y));placed[r]=[r,'%.4f'%(x+2),'%.4f'%(57.85-y),'Top',str(float(d))]
def local(r,n,t):
 for a in b.FindFootprintByReference(r).Pads():
  if a.GetNetname()=='/'+n:a.SetNetCode(code(t))
tracks=b.GetTracks()
for t in tracks:
 n=t.GetNetname().lstrip('/');x,y=xy(t.GetStart());u,v=xy(t.GetEnd())
 if n=='VCMP' and t.GetLayer()==6 and x==20.675:b.Remove(t);continue
 if n=='VCMP' and t.GetLayer()==6 and u==20.675:b.Remove(t);continue
 if (x,y) in [(25.725,21.9),(25.125,20.25),(22.5,20.25),(21.225,22.4)]:b.Remove(t);continue
 if n=='VREF' and (x,y)==(22.975,51.375):
  b.Remove(t);trace('VREF',(22.975,52.375),(23.875,52.375),(23.925,52.425),w=.27);continue
 if n=='GND' and (x,y)==(27.525,53.1) and u==26.175:
  b.Remove(t);trace(n,(27.525,54.1),(27.525,54.05),(26.175,52.7),w=.3);continue
 if n=='GND' and (x,y)==(25.025,52.975):
  b.Remove(t);trace(n,(25.025,53.975),(25.025,53.85),(26.175,52.7),w=.44);continue
 if 18<=x<=28 and y>=51:t.Move(k.VECTOR2I(0,1000000));continue
 if n=='VREF' and v==51.425 and y==48.1:
  t.SetStart(pt(x,y+1));t.SetEnd(pt(u,v+1))
  t=k.PCB_TRACK(b);t.SetStart(pt(x,y));t.SetEnd(pt(x,y+1));t.SetWidth(250000);t.SetLayer(2);t.SetNetCode(code(n));b.Add(t);continue
 if n=='VREF' and x==18.725:b.Remove(t);trace(n,(18.725,50.7),(19.2,50.7),(20.875,52.375),w=.3);continue
 if (x,y) in [(23.25,13.63),(24.275,13.63),(32.175,29.79),(33.085,29.79),(24.905,31.1),(23.69,31.1),(26.455,31.1),(27.36,30.635),(30.625,29.79),(30.63,28.75),(21.7,13.63),(20.675,13.63)]:
  b.Remove(t);continue
for j in range(1,5):
 for h in 'CPN':b.Add(k.NETINFO_ITEM(b,'/V'+h+str(j)))
for j in range(1,5):
 dy=10*(j-1);c,a,m=['V'+v+str(j) for v in 'CPN'];rc,rp,rn=names[(j-1)*3:j*3]
 tr=b.GetTracks()
 for t in tr:
  n=t.GetNetname().lstrip('/');x,y=xy(t.GetStart());y=round(y-dy,5)
  if n=='VCMP' and 13<=y<17 and 20<x<24:t.SetNetCode(code(c))
  if n=='VNEG' and 16<=y<17.1 and 29<x<33:t.SetNetCode(code(m))
  if n=='VAMP' and 16.8<=y<19 and 25<=x<28:
   if isinstance(t,k.PCB_VIA):b.Remove(t)
   elif x==26.12:b.Remove(t)
   else:t.SetNetCode(code(a))
 for r,n,h in [('U1','VCMP',c),('C1','VCMP',c),('U2','VAMP',a),('C3','VAMP',a),('U2','VNEG',m),('C4','VNEG',m)]:local(r[0]+str(j)+r[1],n,h)
 def go(n,*pts):trace(n,*[(x,y+dy) for x,y in pts])
 def hole(n,x,y):via(n,x,y+dy)
 if j==1:
  place('C11',23.475,13.05,90)
  go(c,(23.475,13.825),(22.375,13.825));hole(c,22.375,13.825)
  go('GND',(23.475,12.275),(22.375,12.275));hole('GND',22.375,12.275)
 place(rc,20.38,13.33+dy,180,[c,'VCMP'])
 hole('VCMP',19.555,14.32);go('VCMP',(19.555,14.32),(19.555,13.33))
 go(c,(21.205,13.33),(21.88,13.33),(22.375,13.825))
 zone(c,20.37,13.05+dy,23.78,17.39+dy,6)
 place(rp,25.15,20.54+dy,180,['VAMP',a])
 if j==3:
  hole('VAMP',27.25,21.1);go('VAMP',(27.25,21.1),(26.69,20.54),(25.975,20.54))
 else:
  hole('VAMP',27,20.54);go('VAMP',(27,20.54),(25.975,20.54))
 go(a,(24.325,20.54),(25.5,19.365),(25.5,18.85))
 place(rn,31.52,19.48+dy,0,[m,'VNEG'])
 hole('VNEG',33.38,19.48);go('VNEG',(32.345,19.48),(33.38,19.48))
 hole(m,30.695,18.52);go(m,(30.695,19.48),(30.695,18.52))
 zone(m,29.55,15.65+dy,33.02,19+dy,6)
 zone('GND',15.1,12.05+dy,34.45,21.7+dy,0)
 for x,y in [(24.55,12.275),(25.025,17.51),(28.7,14.5),(30.52,13.75),(32.85,13.65),(22.15,18.85),(21.175,18.95)]:
  if j==3 and x in (28.7,22.15):continue
  if j==3 and x==21.175:x=20.475
  if j==3 and x==25.025:x=24.625
  if j==4 and x==30.52:x=29.82
  if j==3 and x==24.55:x,y=23.475,11.245
  hole('GND',x,y)
for r,x,y,d in [('TP4',18.425,54.025,0),('R3',20.875,53.2,90),('R4',22.975,53.2,-90),('C4',25.025,53.2,-90),('TP8',27.525,54.1,0),('TP9',18.85,19.75,0),('TP6',25.85,22.8,0)]:place(r,x,y,d)
trace('GND',(18.85,19.75),(19.35,20.25),(20.025,20.25))
trace('VAMP',(22.5,20.25),(23.125,20.25),(23.445,19.93));via('VAMP',23.445,19.93)
zone('VAMP',22.85,19.22,25.65,20.98,6)
trace('VAMP',(25.85,22.8),(25.85,23.85));via('VAMP',25.85,23.85)
place('C83',25.68,32.27,180)
trace('VAMP',(26.455,32.27),(26.455,31.02),(25.975,30.54))
trace('GND',(24.905,32.27),(24.9,32.275),(23.475,32.275))
place('C84',31.6,30.96,0)
trace('VNEG',(30.825,30.96),(29.8,30.96));via('VNEG',29.8,30.96)
trace('GND',(32.375,30.96),(33.355,30.96));via('GND',33.355,30.96)
stitch=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA) and t.GetNetname()=='GND' and xy(t.GetPosition())==(4.9,1.45)]
assert len(stitch)==1
stitch[0].SetPosition(pt(5.06,1.45))
k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
for ext in ['BOM','CPL']:
 rows=list(csv.reader(open('../M62T/M62T-'+ext+'.csv')))
 if ext=='BOM':
  for row in rows:
   if row[0]=='1R':row[1]+=','+','.join(names)
 else:rows=[placed.get(r[0],r) for r in rows]+[placed[n] for n in names]
 with open('M62U-'+ext+'.csv','w',newline='') as f:csv.writer(f).writerows(rows)
import runpy
runpy.run_path('hex.py')
