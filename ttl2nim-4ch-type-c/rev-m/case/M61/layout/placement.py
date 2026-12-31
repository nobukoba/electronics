from pathlib import Path
import pcbnew as k,os,csv,re,json
root=Path(os.environ['REV'])
b=k.LoadBoard(str(root/'MGR-LN/pcb/ttl2nim-mgr.kicad_pcb'))
def p(x,y):return k.VECTOR2I_MM(x+87.125,y+46.5)
def xy(a):return [round(a.x/1e6-87.125,5),round(a.y/1e6-46.5,5)]
def line(a,c,layer=k.Edge_Cuts):
 s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(layer);s.SetStart(p(*a));s.SetEnd(p(*c));s.SetWidth(k.FromMM(.05 if layer==k.Edge_Cuts else .14));b.Add(s)
def rect(x,y,w,h,l):
 q=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
 for a,c in zip(q,q[1:]+q[:1]):line(a,c,l)
def title(s,x,y):
 a=k.PCB_TEXT(b);a.SetText(s);a.SetPosition(p(x,y));a.SetTextSize(k.VECTOR2I_MM(.75,.75));a.SetTextThickness(k.FromMM(.12));a.SetLayer(k.Dwgs_User);b.Add(a)
for a in list(b.GetDrawings()):b.Delete(a)
rect(0,0,49.5,54,k.Edge_Cuts)
rect(20.8,-1.5,10.1,11.6,k.Dwgs_User)
title('DC-044A   FIT ONLY',25.85,4)
rect(32,.5,11,4,k.Dwgs_User)
title('DC PROTECTION',37.5,2)
title('SOURCE SELECT',37.5,3.3)
title('M61   PLACEMENT STUDY   /   NOT FOR FABRICATION',24.75,-4)
fp={f.GetReference():f for f in b.GetFootprints()}
loc={'H1':(2.25,2.25),'H2':(2.25,51.75),'H3':(47.25,2.25),'H4':(47.25,51.75),'J9':(10.45,2.15),
'R5':(33.0,6.0,0),'R9':(33.0,7.6,0),'TP3':(46.4,8.1)}
loc.update(R1=(12.7,8.45,0),R2=(8.4,8.45,0),D11=(11.05,7.12,180),D12=(9.45,7.12,0),D10=(13.4,7.12,0),D1=(17.25,2.65,90),C9=(19.45,2.05,90),R51=(19.82,5.35,270),C10=(17.45,5.95,0),U2=(16.68,8.65,180),C5=(19.9,8.7,90),R10=(8.8,10.15,0),R50=(12.1,10.15,0),C8=(5.4,9.5,90),R6=(3.55,9.5,90),TP1=(2,6.2),TP2=(14.65,11.85),TP7=(45.2,5.95))
for i in range(4):
 for n,x in [(i+1,9.7),(i+5,39.8)]:loc['J'+str(n)]=(x,15.5+i*10)
for r in ['U1','C1','C2','C3','R8','C7']:
 x,y=xy(fp[r].GetPosition());loc[r]=(x+1.5,y)
for r,f in fp.items():
 if r in loc:
  x,y,*a=loc[r];f.SetPosition(p(x,y))
  if a:f.SetOrientationDegrees(a[0])
 f.Reference().SetVisible(False);f.Value().SetVisible(False)
for t in list(b.GetTracks()):
 n=str(t.GetNetname());a,c=xy(t.GetStart()),xy(t.GetEnd())
 if re.fullmatch('(IN|NIM|DRV|SUM|LP|Q)[1-4]',n):
  for pt,fn in [(a,t.SetStart),(c,t.SetEnd)]:
   if pt[0]==11.875:fn(p(9.7,pt[1]))
   if pt[0]==37.625:fn(p(39.8,pt[1]))
 elif n in ('FLYP','FLYN','VRAW'):t.Move(k.VECTOR2I_MM(1.5,0))
 elif n=='GND' and min(a[1],c[1])>=15 and max(a[1],c[1])<=46 and (max(a[0],c[0])<=15.88 or min(a[0],c[0])>=33.62) and (isinstance(t,k.PCB_VIA) or t.GetLayer()==k.B_Cu):
  t.Move(k.VECTOR2I_MM(-2.175 if a[0]<20 else 2.175,0))
 elif n=='GND' and a[0]==16.325 and c[0]==15.875:t.SetEnd(p(13.7,c[1]))
 elif n=='VREF':pass
 elif n in ('VCMP','VAMP','VNEG','GND') and min(a[1],c[1])>=11.25 and min(a[0],c[0])>15 and max(a[0],c[0])<34.45:pass
 else:b.Delete(t)
for z in list(b.Zones()):
 if z.GetNetname()=='GND':
  if z.GetLayer()==k.B_Cu:z.Move(k.VECTOR2I_MM(-2.175 if z.GetBoundingBox().GetPosition().x<110e6 else 2.175,0))
  else:b.Delete(z)
z=k.ZONE(b);z.SetLayer(k.In1_Cu);z.SetNet(b.FindNet('GND'));z.SetLocalClearance(k.FromMM(.2));z.SetMinThickness(k.FromMM(.2));z.SetPadConnection(k.ZONE_CONNECTION_FULL)
z.Outline().NewOutline()
for x,y in [(.35,.35),(49.15,.35),(49.15,53.65),(.35,53.65)]:z.Outline().Append(p(x,y))
b.Add(z)
def wire(n,w,*pts,layer=k.F_Cu):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetNet(b.FindNet(n));t.SetLayer(layer);t.SetWidth(k.FromMM(w));t.SetStart(p(*a));t.SetEnd(p(*c));b.Add(t)
def via(n,x,y):
 v=k.PCB_VIA(b);v.SetPosition(p(x,y));v.SetWidth(k.FromMM(.55 if x==16.68 else .6));v.SetDrill(k.FromMM(.3));v.SetLayerPair(k.F_Cu,k.B_Cu);v.SetNet(b.FindNet(n));b.Add(v)
for a,c in [((5.4,8.725),(4.56,8.13)),((10.7,7.12),(10.25,7.85)),((13.75,7.12),(14.26,7.68)),((17.8175,8.65),(16.68,8.65)),((18.225,5.95),(18.46,4.92)),((19.9,7.925),(19.85,6.83)),((35.375,5.15),(34.35,5.05)),((35.375,8.4),(36.25,9)),((44.975,11.275),(45.975,11.275)),((46.4,8.1),(47.5,8.1))]:
 wire('GND',.35,a,c);via('GND',*c)
for a,c in [((7.7,5.23),(6.13,5.15)),((13.2,5.23),(14.77,5.15)),((9.8,7.12),(10.25,7.85)),((9.225,8.45),(10.25,7.85)),((13.525,8.45),(14.26,7.68)),((19.82,6.175),(19.85,6.83)),((37.2375,9),(36.25,9))]:wire('GND',.32,a,c)
wire('CC1',.2,(10.95,5.23),(10.95,6.3),(11.4,6.75),(11.4,7.12),(11.875,7.595),(11.875,8.45))
wire('CC2',.2,(9.95,5.23),(9.95,6.02),(9.1,6.87),(9.1,7.12),(8.6,7.12),(7.575,8.145),(7.575,8.45))
wire('CT',.25,(15.5425,7.7),(15.5425,7.0825),(16.675,5.95))
wire('VPUMP',.55,(35.375,9.95),(37.2375,9.95),(39.5125,9.95))
wire('VNEG',.5,(42.925,8.325),(43.575,8.325),(44.975,9.725))
wire('VNEG',.3,(45.2,5.95),(45.2,6.9),(43.775,8.325),(43.575,8.325))
via('VNEG',40,11.65)
wire('VNEG',.45,(42.925,8.325),(42.925,10.875),(42.15,11.65),(40,11.65))
wire('VSW',.55,(32.175,6),(32.175,7.6))
wire('VPUMP',.5,(33.825,6),(33.825,7.6),(33.825,9.45),(34.325,9.95),(35.375,9.95))
wire('VUSB',.4,(3.55,10.325),(5.4,10.275))
wire('VSW',.45,(15.5425,8.65),(15.5425,9.6))
wire('VBLOCK',.35,(17.8175,7.7),(18.865,7.7),(18.865,9.6),(17.8175,9.6))
wire('VBUS',.4,(8.93,5.23),(8.93,4.05),(9.43,3.55),(11.47,3.55),(11.97,4.05),(11.97,5.23),(11.97,6.27),(12.82,7.12),(13.05,7.12))
wire('VBUS',.55,(11.47,3.55),(15.4,3.55),(16.05,2.9),(16.05,1.8),(16.6,1.25),(17.25,1.25))
wire('VBLOCK',.45,(17.25,4.05),(18.225,4.05),(19.45,2.825))
wire('VBLOCK',.45,(17.25,4.05),(16.18,4.05))
via('VBLOCK',16.18,4.05)
via('VBLOCK',16.68,7.7)
wire('VBLOCK',.5,(16.18,4.05),(16.18,7.24),(16.68,7.7),layer=k.B_Cu)
wire('VBLOCK',.35,(16.68,7.7),(17.8175,7.7))
wire('DAMP',.3,(19.45,1.275),(20.32,1.275),(20.32,3.825),(19.82,4.325),(19.82,4.525))
via('VCMP',19.9,10.53)
wire('VCMP',.45,(19.9,9.475),(19.9,10.53))
wire('VCMP',.45,(3.55,8.675),(3.55,7.57),(4.05,7.07),(6.95,7.07))
via('VCMP',6.95,7.07)
wire('VSW',.5,(7.975,10.15),(8.56,9.36))
via('VSW',8.56,9.36)
wire('VSW',.5,(11.275,10.15),(11.275,9.4))
via('VSW',11.275,9.4)
via('VSW',14.47,10.1)
wire('VSW',.5,(15.5425,9.6),(14.47,10.1))
via('VSW',2.95,6.2)
wire('VSW',.35,(2,6.2),(2.95,6.2))
wire('VSW',.55,(2.95,6.2),(3.9,6.2),(6.98,9.28),(8.56,9.36),(11.155,9.28),(11.275,9.4),(13.77,9.4),(14.47,10.1),(17,10.1),(17.5,9.6),(20.1,9.3),(21.4,10.6),(30,10.6),(32.175,8.425),layer=k.B_Cu)
via('VSW',32.175,8.425)
wire('VSW',.45,(32.175,7.6),(32.175,8.425))
wire('VUSB',.5,(5.4,10.275),(6.625,11.5),(9.625,11.5),(12.925,11.5),(14.65,11.85))
for x in (9.625,12.925):wire('VUSB',.45,(x,10.15),(x,11.5))
wire('VUSB',.4,(14.65,11.85),(15.68,10.82),(18.35,10.82),(18.82,11.29),(26.25,11.29),(27.2,12.5))
b.BuildListOfNets();k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard('M61-layout-draft.kicad_pcb',b)
def wh(v):return [v.x/1e6,v.y/1e6]
def dim(f):
 bb=f.GetBoundingBox(False,False)
 return [*xy(bb.GetPosition()),*wh(bb.GetSize())]
with open('layout.json','w') as h:
 json.dump(dict(parts={r:[*xy(f.GetPosition()),f.GetOrientationDegrees(),dim(f),[[*xy(pad.GetPosition()),*wh(pad.GetSize()),pad.GetOrientationDegrees(),pad.GetDrillSizeX()/1e6,str(pad.GetNetname())] for pad in f.Pads()]] for r,f in fp.items()},lines=[[str(t.GetNetname()),*xy(t.GetStart()),*xy(t.GetEnd()),(t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth())/1e6,t.GetLayer()] for t in b.GetTracks()]),h)
print(len(fp),len(b.GetTracks()))
