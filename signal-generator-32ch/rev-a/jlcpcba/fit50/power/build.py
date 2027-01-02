"""Exploratory placement and local supply routing ONLY. KiCad 10 Python."""
import json,math,re,csv
from pathlib import Path
import pcbnew as k
s=Path('../../q30/sg32.kicad_pcb').read_text('utf8')
s=re.sub(r'(?ms)^\t\((?:segment|via|gr_text)\n?.*?^\t\)$','',s)
s=s.replace(' 119.6)',' 110)').replace(' 119.25)',' 109.65)')
Path('sg32.kicad_pcb').write_text(s,'utf8')
b=k.LoadBoard('sg32.kicad_pcb')
F=b.FindFootprintByReference
def v(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
def pos(x,y):return v(x+100,y+60)
def xy(p):return round(p.x/1e6-100,6),round(p.y/1e6-60,6)
for n,(x,y) in json.load(open('../shift-right4.json')).items():
 f=F(n);f.SetPosition(f.GetPosition()+v(x,y))
def point(n,net):
 return max([xy(p.GetPosition()) for p in F(n).Pads() if p.GetNetname()=='/'+net],key=lambda a:a[1])
def measure():
 rows={}
 for a,d,net in [('L4','C75','EXT5'),('R36','C72','DAMP'),('R36','C76','DAMP')]+sum(([('U'+str(4+i),'C'+str(8+2*i),'EXT5'),('L'+str(1+i),'C'+str(9+2*i),net)] for i,net in enumerate(['1V0','1V8','2V5'])),[]):
  rows[a+'-'+d]=round(math.dist(point(a,net),point(d,net)),3)
 for c,n in zip(['C59','C60','C61','C62'],['1V0','1V0','1V8','2V5']):
  rows[c+'-U1']=round(min(math.dist(point(c,n),xy(p.GetPosition())) for p in F('U1').Pads() if p.GetNetname()=='/'+n),3)
 return rows
old=measure()
moves=dict(TP12=(17.5,21.6),C62=(41,28),C60=(41,22),C61=(59.7,35.55),C22=(58,32.8),C23=(61.2,32.8),C59=(54,35.45),C13=(5.7,38.85),L3=(8,35.45),C8=(14.72,16.96),C10=(14.72,27.15),C12=(17.42,36.4),C9=(13.67,19.7),C11=(13.15,30.31),C75=(5.56,18.96),C76=(3.43,18.96),C72=(1.31,20.98),R21=(5.1,22),TP14=(1.35,24.4),C67=(39,35.6),C69=(42.2,35.6),C66=(45.4,35.6),C64=(48.6,35.6))
for n,pt in moves.items():F(n).SetPosition(pos(*pt))
for n in ('C62','C60','C13'):F(n).SetOrientationDegrees(180)
for n in ('C22','C23'):F(n).SetOrientationDegrees(0)
g={f.GetReference():k.SHAPE_POLY_SET(f.GetCourtyard(k.F_CrtYd)) for f in b.GetFootprints()}
print('collisions',[(a,c) for a in g for c in g if a<c and g[a].Collide(g[c],0)])
for n in ('H1','H2','H3','H4'):
 assert not any(g[n].Collide(g[m],220000) for m in g if m!=n)
new=measure()
for a in old:print(a,old[a],new[a])

assert not any(g[a].Collide(g[c],0) for a in g for c in g if a<c)
def wire(net,w,*pts,layer=k.F_Cu):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetLayer(layer);t.SetNet(b.FindNet('/'+net));t.SetWidth(round(w*1e6));t.SetStart(pos(*a));t.SetEnd(pos(*c));b.Add(t)
def link(a,c,net,w):
 wire(net,w,point(a,net),point(c,net))
for i,n in enumerate(['1V0','1V8','2V5']):
 u='U'+str(4+i);l='L'+str(1+i)
 sw='SW'+str(1+i)
 if i==1:wire(sw,.52,point(u,sw),(8.4,27.15),point(l,sw))
 elif i==2:wire(sw,.52,point(u,sw),(10.8,36.4035),(9.35,36.4035))
 else:link(u,l,sw,.52)
 link(u,'C'+str(8+2*i),'EXT5',.55)
 link(l,'C'+str(9+2*i),n,.8)
link('L4','C75','EXT5',.75)
link('L4','R36','EXT5',.45)
link('R36','C72','DAMP',.55)
link('R36','C76','DAMP',.55)
def rect(p):
 a=p.GetBoundingBox();return (*xy(a.GetPosition()),*xy(a.GetEnd()))
pads=[(rect(p),p.GetNetname(),f.GetReference()) for f in b.GetFootprints() for p in f.Pads()]
gap=min(math.hypot(max(0,x-X2,x2-X),max(0,y-Y2,y2-Y)) for (x,y,X,Y),_,n in pads if n=='J1' for (x2,y2,X2,Y2),_,m in pads if m.startswith(('C','R','L','U')))
print('J1 pad gap',gap)
assert gap>=2.03
def dist(q,r):
 x,y=q;a,c,A,C=r
 return math.hypot(max(a-x,0,x-A),max(c-y,0,y-C))
def seg(q,u,v):
 a,c=u;d,e=v[0]-a,v[1]-c;t=max(0,min(1,((q[0]-a)*d+(q[1]-c)*e)/max(1e-9,d*d+e*e)))
 return math.dist(q,(a+t*d,c+t*e))
vias=[]
def stitch(ref,net):
 p=point(ref,net)
 around=[(a,n) for a,n,r in pads if dist(p,a)<4]
 lines=[(xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/2e6,t.GetNetname()) for t in b.GetTracks() if not isinstance(t,k.PCB_VIA) and t.GetLayer()==k.F_Cu]
 for rad in range(85,251,5):
  for j in range(16):
   a=math.pi*j/8;q=tuple(round(c+rad*.01*d,5) for c,d in zip(p,[math.cos(a),math.sin(a)]))
   if min(q)<.65 or min((math.dist(q,v) for v in vias),default=12)<.82:continue
   if any(dist(q,r)<.48 or (n!='/'+net and any(dist((p[0]+(q[0]-p[0])*i/8,p[1]+(q[1]-p[1])*i/8),r)<.415 for i in range(1,9))) for r,n in around):continue
   if any(seg(q,u,v)<w+.465 or n!='/'+net and min(seg(u,p,q),seg(v,p,q))<w+.405 for u,v,w,n in lines):continue
   t=k.PCB_VIA(b);t.SetNet(b.FindNet('/'+net));t.SetPosition(pos(*q));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
   wire(net,.38,p,q);vias.append(q);print(ref,net,rad/100);return
 print('FAIL',ref,net)
for n in 'U4 U5 U6 C8 C10 C12 C9 C11 C13 C75 C72 C76 C59 C60 C61 C62'.split():stitch(n,'GND')
for c,n in zip(['C59','C60','C61','C62'],['1V0','1V0','1V8','2V5']):
 for nn in ('GND',n,n):stitch(c,nn)
assert len(vias)==28
for i,(net,ball,via) in enumerate([
 ('1V0',(55.5,25.9),(55,26.4)),
 ('1V0',(52.5,22.9),(52,22.4)),
 ('1V8',(56.5,26.9),(57,27.4)),
 ('2V5',(49.5,28.9),(49,29.4))]):
 assert any(p.GetNetname()=='/'+net and xy(p.GetPosition())==ball for p in F('U1').Pads()),(net,ball)
 t=k.PCB_VIA(b);t.SetNet(b.FindNet('/'+net));t.SetPosition(pos(*via));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
 wire(net,.19,ball,via)
 q,r=vias[17+3*i:19+3*i]
 wire(net,.65,q,r,via,layer=b.GetLayerID('In3.Cu')) if i in (0,2) else wire(net,.65,r,q,via,layer=b.GetLayerID('In3.Cu'))
 print('branch',net,q,r,via)
for ball,via in [((54.5,25.9),(54,26.4)),((52.5,21.9),(52,21.4)),((57.5,26.9),(58,27.4)),((48.5,29.9),(48,30.4))]:
 t=k.PCB_VIA(b);t.SetNet(b.FindNet('/GND'));t.SetPosition(pos(*via));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
 wire('GND',.19,ball,via)
for n in ['C71','C73','C74','U11']:stitch(n,'GND')
for n,net in [('C9','1V0'),('C11','1V8'),('C13','2V5'),('C8','EXT5'),('C10','EXT5'),('C12','EXT5'),('C75','EXT5')]:
 stitch(n,net); print('tap',n,vias[-1])
inner=b.GetLayerID('In3.Cu')
p1,p2,p3,a,c,d,e=vias[-7:]
wire('1V0',1.25,p1,(18,21.1),(19.3,19.8),(41.375,19.8),vias[20],layer=inner)
wire('1V0',.85,vias[20],(47,22),(51.425,26.425),vias[17],layer=inner)
wire('1V8',1,p2,(17,31.56),(17.3,31.26),(22,31.26),(28.3,37.56),(57.72,37.56),vias[23],layer=inner)
wire('2V5',.9,p3,(9,37.5),(14,37.5),(14.9,38.4),(19,38.4),(22.9,34.5),(24,34.5),(29,29.5),(42.075,29.5),vias[26],layer=k.B_Cu)
wire('EXT5',.85,e,(6.7,17.2),(10,17.2),a,layer=k.B_Cu)
wire('EXT5',.85,a,c,(16.645,29.0),d,layer=k.B_Cu)
wire('RAW5',.65,point('U11','RAW5'),(6.4,10.89),(7,10.7),point('J3','RAW5'))
wire('SOFT5',.55,point('U11','SOFT5'),(2.8025,11.95),(5,11.95),(6.5,13.15),point('L4','SOFT5'))
for i in range(3):
 n='FB'+str(i+1);u='U'+str(i+4);r='R'+str(20+i*3);h='R'+str(19+i*3)
 link(u,r,n,.17);link(r,h,n,.17);stitch(r,'GND')
link('U11','C73','CT',.2)
link('R37','C74','START',.2)
for ref,net in [('U11','RAW5'),('C71','RAW5'),('U11','START'),('R37','START'),('R19','1V0'),('R22','1V8'),('R25','2V5')]:
 stitch(ref,net);print('sense',ref,vias[-1])
wire('RAW5',.45,(5.725,7.45),(5.05,8.125),(5.05,10.8625),(5.89067,11.70317),layer=k.B_Cu)
wire('START',.20,(6.2275,8.99),(5.4,8.99),(3,11.39),(2.03,12.0022),layer=inner)
wire('1V0',.2,(16.725,14),(18,15.275),(18,19),(16.8,21.05),layer=inner)
wire('1V8',.2,(17.413,24),(18,24.587),(18,31.26),layer=inner)
wire('2V5',.2,(20.0187,32.4),(20.0187,37.3813),layer=k.B_Cu)
q=(1.6,11.17)
t=k.PCB_VIA(b);t.SetNet(b.FindNet('/RAW5'));t.SetPosition(pos(*q));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
wire('RAW5',.18,point('R37','RAW5'),q)
wire('RAW5',.18,q,(3.8,11.15),(5.05,10.8625),layer=k.B_Cu)
wire('EXT5',.19,(9.8625,15.0551),(11,15.0551),(11,16.96),(12.1375,16.96))
k.SaveBoard('sg32.kicad_pcb',b)
