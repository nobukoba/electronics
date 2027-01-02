from pathlib import Path
import re,uuid,csv,zipfile
import pcbnew as k
def fresh(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'M62T'+x))
with zipfile.ZipFile('../M62S/M62S-KiCad.zip') as z:
 for f in z.namelist():
  p=Path('KiCad',f.replace('M62S','M62T'));p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(f).replace(b'M62S',b'M62T'))
p=Path('KiCad/M62T.kicad_sch')
s=p.read_text(encoding='utf8');ids={}
for old,new,x,net in [('C80','C85',106.045,'PF1'),('C81','C86',197.485,'NF1')]:
 def copy(l):
  l=re.sub(r'\(uuid ([\w-]+)\)',lambda m:'(uuid '+fresh(m[1])+')',l)
  return re.sub(r'\((at|xy) ([\d.]+) ',lambda m:'('+m[1]+' '+str(round(float(m[2])-10.16,5))+' ',l.replace(old,new))
 def line(start):return next(l for l in s.splitlines() if l.startswith(start))
 sym=copy(next(l for l in s.splitlines() if '"Reference" "'+old+'"' in l))
 ids[new]=re.search(r'\(uuid ([\w-]+)',sym)[1]
 extra=[sym,copy(line(f'(wire(pts(xy {x} 15.24)(xy {x} 18.415)')).replace(f'(xy {round(x-10.16,5)} 15.24)',f'(xy {x} 18.415)'),copy(line(f'(global_label "GND"(shape bidirectional)(at {x} 22.86')),copy(line(f'(wire(pts(xy {x} 22.225'))]
 s=s.rstrip()[:-1]+'\n'+'\n'.join(extra)+'\n)\n'
def shift(l):
 if re.search(r' (172.72|178.435|184.785) (18.415|19.685|21.59|23.495)(?: 0)?\)',l):
  return re.sub(r'\((at|xy) ([\d.]+) ',lambda m:'('+m[1]+' '+str(round(float(m[2])-5.08,5))+' ',l)
 return l
s='\n'.join(shift(l) for l in s.splitlines())+'\n'
s=s.replace('2 × RC    /    2.4 Ω・10 µF','2.4 Ω × 2   /   20 → 10 µF')
p.write_text(s,encoding='utf8')
p=p.with_suffix('.kicad_pcb').resolve();b=k.LoadBoard(str(p))
def pt(x,y):return k.VECTOR2I(round((x+87.125)*1e6),round((y+46.5)*1e6))
def xy(v):return round(v.x/1e6-87.125,5),round(v.y/1e6-46.5,5)
dy=k.VECTOR2I(0,1400000)
moved=set()
for f in b.GetFootprints():
 if xy(f.GetPosition())[1]>=12:
  moved.add(f.GetReference());f.Move(dy)
for ref in ['R71','R72','R73']:b.FindFootprintByReference(ref).Move(k.VECTOR2I(0,-800000))
b.FindFootprintByReference('C7').Move(k.VECTOR2I(650000,0))
draw=b.GetDrawings()
for d in draw:
 if d.GetLayer()==k.Edge_Cuts:
  if xy(d.GetStart())[1]>50:d.SetStart(d.GetStart()+dy)
  if xy(d.GetEnd())[1]>50:d.SetEnd(d.GetEnd()+dy)
 elif d.GetLayer()==k.B_SilkS and not (hasattr(d,'GetText') and d.GetText() in ('TTL / LVCMOS','NIM')):d.Move(dy)
for z in b.Zones():
 if z.GetIsRuleArea():
  if z.GetBoundingBox().GetY()>80000000:z.Move(dy)
 else:
  line=z.Outline().Outline(0)
  for i in range(line.PointCount()):
   a=line.CPoint(i)
   if xy(a)[1]>45:line.SetPoint(i,a+dy)
b.GetDesignSettings().SetAuxOrigin(pt(-2,57.85))
def wire(net,a,c,w=.55,l=0):
 t=k.PCB_TRACK(b);t.SetStart(pt(*a));t.SetEnd(pt(*c));t.SetLayer(l);t.SetWidth(round(w*1e6));t.SetNetCode(b.FindNet(net).GetNetCode());b.Add(t)
def via(x,y):
 v=k.PCB_VIA(b);v.SetPosition(pt(x,y));v.SetWidth(620000);v.SetDrill(300000);v.SetNetCode(b.FindNet('GND').GetNetCode());b.Add(v)
tr=b.GetTracks()
for t in tr:
 a=xy(t.GetStart());c=xy(t.GetEnd())
 if a==(46.32,11.575):t.SetPosition(pt(47.05,11.575));continue
 if a==(45.45,11.575):
  t.SetStart(pt(46.1,11.575))
  if c[0]>46:t.SetEnd(pt(47.05,11.575))
  continue
 if c==(45.45,10.025):
  t.SetEnd(pt(45.475,10.025));wire('/VNEG',(45.475,10.025),(46.1,10.025),.5);continue
 if a==(33.135,5.145):t.SetPosition(pt(33.055,5.175));continue
 if c==(33.135,5.145):
  t.SetEnd(pt(33.775,5.895));wire('GND',(33.775,5.895),(33.055,5.175),.34);continue
 if a==(34.05,5.05):t.SetPosition(pt(34.395,5.175));continue
 if c==(34.05,5.05):
  if a==(33.775,6.0):
   t.SetEnd(pt(33.775,5.795));wire('GND',(33.775,5.795),(34.395,5.175),.44)
  else:
   t.SetEnd(pt(35.35,5.175));wire('GND',(35.35,5.175),(34.395,5.175),.44)
  continue
 if a==(33.56,1.55) and c==(34.49,1.55):
  t.SetEnd(pt(33.56,1.4));wire('/VDC',(33.56,1.4),(34.21,.75),.32);wire('/VDC',(34.21,.75),(34.51,.75),.32);continue
 if a==(34.49,1.55):t.SetStart(pt(34.51,.75));t.SetEnd(pt(34.51,0));continue
 if a==(34.49,.91):t.SetStart(pt(34.51,0));t.SetEnd(pt(37.18,0));continue
 if a==(37.18,.91):t.SetStart(pt(37.18,0));continue
 if a==(36.11,2.15):
  t.SetEnd(pt(36.11,1.37));wire('/EN3',(36.11,1.37),(35.49,.75),.2);continue
 if a==(35.51,1.55):
  t.SetStart(pt(35.49,.75));t.SetEnd(pt(35.49,.80));wire('/EN3',(35.49,.80),(34.51,1.78),.2);wire('/EN3',(34.51,1.78),(34.51,1.83),.2);continue
 if a==(36.53,2.625):
  t.SetEnd(pt(35.795,2.625));wire('/OV3',(35.795,2.625),(35.49,2.93),.2);continue
 if a==(35.51,2.63):t.SetStart(pt(35.49,1.83));t.SetEnd(pt(35.49,2.93));continue
 if a==(33.84,4.295):b.Remove(t);continue
 if c==(33.84,4.295):t.SetStart(pt(34.51,2.93));t.SetEnd(pt(34.51,3.615));wire("GND",(34.51,3.615),(33.775,4.35),.25);continue
 if a[1]>=11.7 and not (a[0]>32 and a[1]<12.2):t.Move(dy)
 elif c[1]>=12.2:
  end=(c[0],round(c[1]+1.4,6));mid=(a[0],round(end[1]-abs(c[0]-a[0]),5))
  if t.GetNetname()=="/VCMP":mid=c
  t.SetEnd(pt(*mid));wire(t.GetNetname(),mid,end,t.GetWidth()/1e6,t.GetLayer())
for ref,parent,x,y in [('C85','C80',.05,9.5),('C86','C81',33,4.35)]:
 f=k.Cast_to_FOOTPRINT(b.FindFootprintByReference(parent).Duplicate(False));f.SetReference(ref);f.SetPath(k.KIID_PATH('/'+ids[ref]));f.SetOrientationDegrees(90 if ref=="C85" else 0);f.SetPosition(pt(x,y));b.Add(f)
 for pad in f.Pads():print(ref,pad.GetNumber(),xy(pad.GetPosition()),pad.GetNetname())
wire('/PF1',(.05,10.275),(.1,10.325));wire('/PF1',(.1,10.325),(1.7,10.325))
wire('GND',(.05,8.725),(.8,7.975),.4);via(.8,7.975)
wire('/NF1',(32.225,4.35),(32.225,6))
wire('GND',(33.775,4.35),(33.775,4.555),.4);wire('GND',(33.775,4.555),(34.395,5.175),.4)
k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
for name in ['BOM','CPL']:
 rows=list(csv.reader(open('../M62S/M62S-'+name+'.csv')))
 if name=='BOM':
  for r in rows:
   if r[0]=='10u':r[1]+=',C85,C86'
 else:
  for r in rows[1:]:
   if r[0]=='C7':r[1]='48.1000'
   if r[0] in ["R71","R72","R73"]:r[2]=str(float(r[2])+.8)
   if r[0] not in moved:r[2]='%.4f'%(float(r[2])+1.4)
  rows.extend([['C85','2.0500','48.3500','Top','90.0'],['C86','35.0000','53.5000','Top','0.0']])
 with open('M62T-'+name+'.csv','w',newline='') as g:csv.writer(g).writerows(rows)
