import FreeCAD as F,Part,MeshPart
from pathlib import Path
s=Part.read('case/M62R-fit.step').Solids
print(len(s))
pcb=next(x for x in s if abs(x.BoundBox.XLength-49.5)<.001 and abs(x.BoundBox.YLength-55.45)<.001)
for name in ['base','lid']:
 a=Part.read('case/'+name+'.step')
 m=MeshPart.meshFromShape(Shape=a,LinearDeflection=.035,AngularDeflection=.2,Relative=False)
 print(name,'solids',len(a.Solids),'valid',a.isValid(),'closed mesh',m.isSolid(),'interference mm3',a.common(pcb).Volume)
 assert len(a.Solids)==1 and a.isValid() and m.isSolid() and abs(a.common(pcb).Volume)<1e-5
 m.write('case/'+name+'.stl')
