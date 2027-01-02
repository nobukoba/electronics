import FreeCAD as F,Part,MeshPart
V=F.Vector
s=Part.read('fit.step').Solids
assert len(s)==36
def gap(a,b):
 if not a.BoundBox.intersect(b.BoundBox):return round(a.distToShape(b)[0],4)
 return -1 if abs(a.common(b).Volume)>1e-5 else round(a.distToShape(b)[0],4)
for j in [0,1]:
 m=MeshPart.meshFromShape(Shape=s[j],LinearDeflection=.035,AngularDeflection=.20,Relative=False)
 print(j,'valid closed',s[j].isValid(),m.isSolid(),s[j].optimalBoundingBox())
 assert m.isSolid() and s[j].isValid()
 m.write(['base','lid'][j]+'.stl')
print('slide',s[0].common(Part.makeBox(53.9,59.3,8,V(-5.075,-5.65,5.501))).Volume)
for j in range(11,36):
 if s[10].BoundBox.intersect(s[j].BoundBox):print('board overlap',j,round(abs(s[10].common(s[j]).Volume),6))
for x in [-1.425,45.175]:
 for y in [-1.75,49.75]:
  for r in [3,3.35]:
   a=Part.makeCylinder(r,14,V(x,y,7.1))
   print('tool/spacer',x,y,r,min((gap(a,t),i) for i,t in enumerate(s) if i>=11 and abs(t.BoundBox.Center.x-x)<25 and abs(t.BoundBox.Center.y-y)<17))
for e in [0,.25]:
 u=Part.makeBox(14.4+2*e,20,7.52+2*e,V(.375-e,54.1-e,5-e))
 d=Part.makeCylinder(7+e,20,V(21.875,53.8-e,10.6),V(0,1,0))
 for name,t,a in [('USB',u,s[35]),('DC',d,Part.makeCompound(s[19:35]))]:
  print(name,e,'base lid pcb neighbor',*[gap(t,b) for b in (s[0],s[1],s[10],a)])
