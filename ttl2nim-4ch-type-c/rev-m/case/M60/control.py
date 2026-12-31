from pathlib import Path
import sys
src=Path(sys.argv[1])
s=(src/'case.py').read_text(encoding='utf8').split("with (root/'holes.csv')")[0]
for a,b in [('55.5,h','59.0,h'),('6.405','7.405'),('7,14.6','7,15.6'),('51.40','54.90'),('44.9','48.4'),('14.4,17.4','15.4,18.4'),('2.05,8.5','2.05,9.5'),('2.55,5.9','2.55,6.9'),('13.65','14.65'),('4.655','5.655'),('4.805','5.805'),('10.8,15.4','10.8,16.4'),('15.95','16.95'),('16.70','17.70'),('16.2,','17.2,'),('21,45.1','15,46.6'),('s=cut(s,box(12.5,47.4,4.65,17,4,8.75))','pass')]:
 assert a in s,a
 s=s.replace(a,b)
s=s.replace('25.65,30.35,35.05,39.75','24.65,28.6,32.55,36.5')
s=s.replace('for y in (-.95,41.5):','for y in (-.95,41.5):\n   if x<0 and y>40:x=-3.45').replace('box(x-1.75,y-2,z,3.5,4,h)','box(x-1.55,y-2,z,3.30,4,h) if x<-3 else box(x-1.75,y-2,z,3.5,4,h)')
exec(s)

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
j=move(j,0,-1,0)
u=rotate(read(lib/'Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.step'),10.5,48.85)
print(bounds(j),bounds(u),flush=True)
def roundcut(w,h,y,r):
 b=box(10.5-w/2,y,8.73-h/2,w,58-y,h)
 fil=BRepFilletAPI_MakeFillet(b)
 for e in items(b,TopAbs_EDGE):
  v=bounds(e)
  if v[4]-v[1]>57.99-y:fil.Add(r,TopoDS.Edge(e))
 return fil.Shape()
def casing(top):
 a=shell(top)
 a=add(a,box(2.0,51.35,10.595 if top else 3.7,17,.35,3.9 if top else 6.895))
 a=cut(a,roundcut(15.2,8.2,52.35,.95))
 a=cut(a,roundcut(9.60,3.92,51.15,1.27))
 if top:
  for x in (20.05,32.55):a=add(a,box(x,42.3,10.595,1.8,9.4,5.5))
  a=add(a,box(21.8,38.9,10.595,10.2,1.7,5.5))
  for x in (23,29):a=add(a,box(x,42,14.7,1.8,8.9,1.2))
 a=cut(a,box(21.85,51.15,6.8,10.7,1.6,7.8))
 a=cut(a,yc(26,51,10.6,3.55,4))
 print('shell',top,bounds(a),len(list(items(a,TopAbs_SOLID))),BRepCheck_Analyzer(a).IsValid(),flush=True)
 return a
base,lid=casing(False),casing(True)
def chk(a,b,name):
 v=abs(vol(BRepAlgoAPI_Common(a,b).Shape()))
 print(name,round(v,5),round(BRepExtrema_DistShapeShape(a,b).Value(),4),flush=True)
board=box(-.7,-3,5.5,45.15,54.0,1.6)
for x,y in bolts:board=cut(board,cyl(x,y,5,1.25,3))
old=move(read(src/'board.step'),0,0,5.5)
lemo=group(*[a for a in items(old,TopAbs_SOLID) if bounds(a)[3]-bounds(a)[0]>10 and bounds(a)[4]-bounds(a)[1]<10])
print('lemo',len(list(items(lemo,TopAbs_SOLID))))
chk(lemo,lid,'LEMO-lid')
