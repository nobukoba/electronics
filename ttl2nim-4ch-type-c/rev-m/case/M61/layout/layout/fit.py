from pathlib import Path
import sys
src=Path(sys.argv[1])
s=(src/'case.py').read_text(encoding='utf8').split("with (root/'holes.csv')")[0]
for a,b in [('55.5,h','59.0,h'),('6.405','7.405'),('7,14.6','7,15.6'),('51.40','54.90'),('44.9','48.4'),('14.4,17.4','15.4,18.4'),('2.05,8.5','2.05,9.5'),('2.55,5.9','2.55,6.9'),('13.65','14.65'),('4.655','5.655'),('4.805','5.805'),('10.8,15.4','10.8,16.4'),('15.95','16.95'),('16.70','17.70'),('16.2,','17.2,'),('21,45.1','15,46.6'),('s=cut(s,box(12.5,47.4,4.65,17,4,8.75))','pass')]:
 assert a in s,a
 s=s.replace(a,b)
s=s.replace('25.65,30.35,35.05,39.75','24.65,28.6,32.55,36.5')
# Center the pattern on PCB and enclosure, all four offsets 2.25 mm.
for a,b in [('-5.04,48.79','-7.215,50.965'),('-3.05,-3.45,lo,49.85','-5.225,-3.45,lo,54.2'),
            ('-2.90,46.65','-5.075,48.825'),('(-5.75,1),(49.5,-1)','(-7.925,1),(51.675,-1)'),
            ('(15.5,28.25)','(13.325,30.425)'),('5.2,y-.9,3.35,33.35','3.025,y-.9,3.35,37.7'),
            ('(5.9,34.85)','(3.725,37.025)'),('(11.6,32.15)','(9.425,34.325)'),
            ("'IN',3.2","'IN',1.025"),("'OUT',40.6","'OUT',42.775"),("'3.3V',10.2","'3.3V',8.025"),("'NIM',33.3","'NIM',35.475")]:
 assert a in s,a
 s=s.replace(a,b)
exec(s)
bolts=[(x,y) for x in (-.625,44.375) for y in (-.75,48.75)]
assert all(abs(abs(x-21.875)-22.5)<1e-7 and abs(abs(y-24)-24.75)<1e-7 for x,y in bolts)
from OCP.gp import gp_Ax1
def rotate(s,x,y):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.pi)
 return move(BRepBuilderAPI_Transform(s,t,False).Shape(),x,y,7.1)
# DC-044A-20A bounding envelope and slot envelopes, not a production footprint
def yc(x,y,z,r,length):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,1,0)),r,length).Shape()
j=cut(box(22.15,41.9,7.1,10.10,11.6,7.2),yc(26,44.5,10.6,2.95,10))
j=add(j,yc(26,44.1,10.6,1,8.9))
for x,y,w in [(32.15,50.45,.6),(22.35,50.45,.6),(31.3,43.2,.8),(26,43.2,.8),(22.8,43.2,.8)]:
 j=add(j,box(x-w/2,y-1,4.4,w,2,2.9))
j=add(j,box(25.05,49.4,5.6,1.9,1.9,1.6))
j=move(j,-4.125,-1,0)
u=rotate(read(lib/'Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.step'),7.575,48.85)
print(bounds(j),bounds(u),flush=True)
def roundcut(w,h,y,r):
 b=box(7.575-w/2,y,8.73-h/2,w,58-y,h)
 fil=BRepFilletAPI_MakeFillet(b)
 for e in items(b,TopAbs_EDGE):
  v=bounds(e)
  if v[4]-v[1]>57.99-y:fil.Add(r,TopoDS.Edge(e))
 return fil.Shape()
def casing(top):
 a=shell(top)
 if not top:
  # Clear the USB shell solder region, keeping the full hexagonal nut seat.
  a=cut(a,box(2.10,44.45,4.55,3,6.5,1.5))
 a=add(a,box(-.7,51.35,10.595 if top else 3.7,17,.35,3.9 if top else 6.895))
 a=cut(a,roundcut(15.2,8.2,52.35,.95))
 a=cut(a,roundcut(9.60,3.92,51.15,1.27))
 if top:
  for x in (15.925,28.425):a=add(a,box(x,42.3,10.595,1.8,9.4,5.5))
  a=add(a,box(17.675,38.9,10.595,10.2,1.7,5.5))
  for x in (18.875,24.875):a=add(a,box(x,42,14.7,1.8,8.9,1.2))
 a=cut(a,box(17.725,51.15,6.8,10.7,1.6,7.8))
 a=cut(a,yc(21.875,51,10.6,3.55,4))
 print('shell',top,bounds(a),len(list(items(a,TopAbs_SOLID))),BRepCheck_Analyzer(a).IsValid(),flush=True)
 return a
base,lid=casing(False),casing(True)
def chk(a,b,name):
 v=abs(vol(BRepAlgoAPI_Common(a,b).Shape()))
 print(name,round(v,5),round(BRepExtrema_DistShapeShape(a,b).Value(),4),flush=True)
board=box(-2.875,-3,5.5,49.5,54.0,1.6)
for x,y in bolts:board=cut(board,cyl(x,y,5,1.25,3))
old=move(read(src/'board.step'),0,0,5.5)
lemo=group(*[move(a,-2.175 if bounds(a)[0]<0 else 2.175,0,0) for a in items(old,TopAbs_SOLID) if bounds(a)[3]-bounds(a)[0]>10 and bounds(a)[4]-bounds(a)[1]<10])
print('lemo',len(list(items(lemo,TopAbs_SOLID))))
metal=[]
for x,y in bolts:
 screw=add(add(cyl(x,y,2.8,1,13.9),cone(x,y,16.7,1,2,1)),cyl(x,y,17.7,2,.1))
 screw=cut(cut(screw,box(x-.23,y-1.1,17.3,.46,2.2,.65)),box(x-1.1,y-.23,17.3,2.2,.46,.65))
 metal.extend([screw,cut(hexagon(x,y,2.9,4,1.6),cyl(x,y,2.8,1.01,2))])
metal=group(*metal)
usbboot=box(.575,52.65,5.26,14,20,7)
dcboot=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(21.875,53.8,10.6),gp_Dir(0,1,0)),7,15).Shape()
for name,a in [('DC',j),('USB',u),('PCB',board),('LEMO',lemo),('bolts',metal),('USBboot',usbboot),('DCboot',dcboot)]:
 for k,b in [('lid',lid),('base',base)]:chk(a,b,name+'-'+k)
chk(usbboot,dcboot,'boots')
chk(j,lemo,'DC-LEMO')
chk(u,lemo,'USB-LEMO')
chk(j,metal,'DC-screws')
chk(u,metal,'USB-screws')
chk(base,lid,'halves')
chk(metal,board,'screw-PCB')
chk(metal,lemo,'screw-LEMO')
for x,y in bolts:
 print('hole',x+2.875,y+3,'edge',min(x+2.875,46.625-x,y+3,51-y))

pads=group(*[box(7.575+x-.55,48.85+y-.85,5.45,1.1,1.7,1.8) for x in (-4.32,4.32) for y in (-3,.8)])
for n,a in [('base',base),('lid',lid),('metal',metal)]:chk(pads,a,'shield_pads-'+n)
chk(pads,lemo,'shield_pads-lemo')
for dx in [-.2,.2]:
 for dz in [-.2,.2]:
  for k,b in [('lid',lid),('base',base)]:
   for tag,obj in [('shell',u),('grip',usbboot)]:chk(move(obj,dx,0,dz),b,f'{tag}-{k}-{dx}-{dz}')
board=cut(cut(cut(board,j),u),lemo)
pcb=group(board,lemo,u,j)
save(group(base,lid,metal,pcb),'M61A-fit')
v=(src/'preview.py').read_text(encoding='utf8').split('raw=render')[0]
exec(v.replace('az=.77 if not opened else 2.29;el=.79 if not opened else .95','az=2.79;el=.34 if not opened else 1.03').replace('22.25,9.5','25.75,10.75').replace('*15.9','*15.2'))
render().save(root/'closed.png')
render(True).save(root/'open.png')
chk(usbboot,u,'boot-USB')
chk(usbboot,metal,'boot-metal')
