from pathlib import Path
import sys
src=Path(sys.argv[1])
s=(src/'case.py').read_text(encoding='utf8').split("with (root/'holes.csv')")[0]
for a,b in [('55.5,h','62.5,h'),('6.405','7.405'),('7,14.6','7,15.6'),('51.40','58.40'),('44.9','51.9'),('14.4,17.4','15.4,18.4'),('2.05,8.5','2.05,9.5'),('2.55,5.9','2.55,6.9'),('13.65','14.65'),('4.655','5.655'),('4.805','5.805'),('10.8,15.4','10.8,16.4'),('15.95','16.95'),('16.70','17.70'),('16.2,','17.2,'),('21,45.1','15,50.5'),('s=cut(s,box(12.5,47.4,4.65,17,4,8.75))','pass')]:
 assert a in s,a
 s=s.replace(a,b)
exec(s)
from OCP.gp import gp_Ax1
def rotate(s,x,y):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.pi)
 return move(BRepBuilderAPI_Transform(s,t,False).Shape(),x,y,7.1)
j=rotate(read(lib/'Connector_BarrelJack.3dshapes/BarrelJack_CUI_PJ-063AH_Horizontal.step'),27,44)
u=rotate(read(lib/'Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.step'),11.5,52.35)
print(bounds(j),bounds(u),flush=True)
def roundcut(w,h,y,r):
 b=box(11.5-w/2,y,8.73-h/2,w,58-y,h)
 fil=BRepFilletAPI_MakeFillet(b)
 for e in items(b,TopAbs_EDGE):
  v=bounds(e)
  if v[4]-v[1]>57.99-y:fil.Add(r,TopoDS.Edge(e))
 return fil.Shape()
def casing(top):
 a=shell(top)
 a=add(a,box(3.0,54.85,10.595 if top else 3.7,17,.35,3.9 if top else 6.895))
 a=cut(a,roundcut(15.2,8.2,55.85,.95))
 a=cut(a,roundcut(9.60,3.92,54.65,1.27))
 if top:
  for x in (19.9,32.3):a=add(a,box(x,44,10.595,1.8,11.35,7))
  a=add(a,box(21.4,41.0,10.595,11.2,1.7,7))
  a=cut(a,box(21.7,42.7,14.8,10.6,13.55,1.8))
 a=cut(a,box(21.7,54.6,6.8,10.6,1.65,9.6))
 a=cut(a,BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(27,55,12.1),gp_Dir(0,1,0)),3.75,4).Shape())
 print('shell',top,bounds(a),len(list(items(a,TopAbs_SOLID))),BRepCheck_Analyzer(a).IsValid(),flush=True)
 return a
base,lid=casing(False),casing(True)
def chk(a,b,name):
 v=abs(vol(BRepAlgoAPI_Common(a,b).Shape()))
 print(name,round(v,5),round(BRepExtrema_DistShapeShape(a,b).Value(),4),flush=True)
board=box(-.7,-3,5.5,45.15,57.5,1.6)
for x,y in bolts:board=cut(board,cyl(x,y,5,1.25,3))
old=move(read(src/'board.step'),0,0,5.5)
lemo=group(*[a for a in items(old,TopAbs_SOLID) if bounds(a)[3]-bounds(a)[0]>10 and bounds(a)[4]-bounds(a)[1]<10])
print('lemo',len(list(items(lemo,TopAbs_SOLID))))
metal=[]
for x,y in bolts:
 screw=add(add(cyl(x,y,2.8,1,13.9),cone(x,y,16.7,1,2,1)),cyl(x,y,17.7,2,.1))
 screw=cut(cut(screw,box(x-.23,y-1.1,17.3,.46,2.2,.65)),box(x-1.1,y-.23,17.3,2.2,.46,.65))
 metal.extend([screw,cut(hexagon(x,y,2.9,4,1.6),cyl(x,y,2.8,1.01,2))])
metal=group(*metal)
usbboot=box(4.5,56.15,5.26,14,20,7)
dcboot=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(27,57.3,12.1),gp_Dir(0,1,0)),7,15).Shape()
for name,a in [('DC',j),('USB',u),('PCB',board),('LEMO',lemo),('bolts',metal),('USBboot',usbboot),('DCboot',dcboot)]:
 for k,b in [('lid',lid),('base',base)]:chk(a,b,name+'-'+k)
chk(usbboot,dcboot,'boots')
chk(j,lemo,'DC-LEMO')
chk(u,lemo,'USB-LEMO')
chk(j,metal,'DC-screws')
chk(u,metal,'USB-screws')
chk(base,lid,'halves')
for dx in [-.2,.2]:
 for dz in [-.2,.2]:
  for k,b in [('lid',lid),('base',base)]:
   for tag,obj in [('shell',u),('grip',usbboot)]:chk(move(obj,dx,0,dz),b,f'{tag}-{k}-{dx}-{dz}')
board=cut(cut(cut(board,j),u),lemo)
pcb=group(board,lemo,u,j)
save(group(base,lid,metal,pcb),'M58N-fit')
v=(src/'preview.py').read_text(encoding='utf8').split('raw=render')[0]
exec(v.replace('az=.77 if not opened else 2.29;el=.79 if not opened else .95','az=2.79;el=.34 if not opened else 1.03').replace('22.25,9.5','25.75,10.75').replace('*15.9','*15.2'))
render().save(root/'closed.png')
exec(v.replace('az=.77 if not opened else 2.29;el=.79 if not opened else .95','az=math.pi-.12;el=.10').replace('22.25,9.5','54.5,8.73').replace('21.875,54.5','11.5,54.5').replace('*15.9','*55').replace('W,H=1500,1520','W,H=4100,1600').replace('(750,760)','(2050,800)'))
render().crop((730,185,1320,615)).save(root/'detail.png')
chk(usbboot,u,'boot-USB')
chk(usbboot,metal,'boot-metal')
