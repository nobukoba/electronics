import FreeCAD as A,Part
from pathlib import Path
V=A.Vector
root=Path('../../../../case/R12')
case=Part.makeCompound([Part.read(str(root/f'SG32-R12-{k}.step')) for k in ('base','lid')])
def box(x0,y0,z0,x1,y1,z1):return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
# Expanded perimeter band only. Exclude seating faces underneath board.
for tol in (.1,.2):
 for shift in (0,.1,.25):
  m=tol+shift
  edge=box(2.5-m,2.5-m,6.9001,77.5+m,52.5+m,8.5).cut(box(3.5,3.5,6,76.5,51.5,9))
  v=edge.common(case).Volume
  print('edge +/-',tol,'xy shift +/-',shift,'overlap mm3',round(v,5),'gap',round(edge.distToShape(case)[0],4))
  assert abs(v)<1e-6
 # Plug and socket travel with board, front edge can extend by tol.
 print('USB shoulder min gap',round(.85-tol,3),'DC shoulder',round(.70-tol,3))
for name,shape in [('KEL',box(10.845,-3.6,8.5,69.155,13.8,15.5)),('J3',box(11.7,37.1,8.5,20.7,51.5,19.5)),('J2',box(27.93,44.15,8.5,36.87,51.50,11.81))]:
 print(name,'nominal gap',round(shape.distToShape(case)[0],4))
 for shift in (.1,.25):
  b=shape.BoundBox
  test=box(b.XMin-shift,b.YMin-shift,b.ZMin,b.XMax+shift,b.YMax+shift,b.ZMax)
  print(name,'xy shift +/-',shift,'overlap mm3',round(test.common(case).Volume,4),'gap',round(test.distToShape(case)[0],4))
