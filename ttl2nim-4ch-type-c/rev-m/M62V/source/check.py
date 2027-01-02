import FreeCAD as F,Part
V=F.Vector
s=Part.read("fit.step").Solids
assert len(s)==36
def gap(a,b):return round(a.distToShape(b)[0],4)
def vol(a,b):return round(abs(a.common(b).Volume),6)
for i in range(11):
 for j in range(i+1,36):
  if s[i].BoundBox.intersect(s[j].BoundBox):
   v=vol(s[i],s[j])
   if v>1e-5:print('collision',i,j,v)
print('PCB slide',vol(s[0],Part.makeBox(56.2,63,10,V(-6.225,-7.95,5.501))))
for x in [-2.025,45.775]:
 for y in [-3.75,50.85]:
  for r in [3.8,4.35]:
   a=Part.makeCylinder(r,15,V(x,y,7.1))
   print('tool',x,y,r,min((gap(a,t),i) for i,t in enumerate(s) if i>=11 and abs(t.BoundBox.Center.x-x)<25 and abs(t.BoundBox.Center.y-y)<17))
  print('seat',x,y,[(z,round(vol(s[i],Part.makeCylinder(3.30,.01,V(x,y,z)))/.01,2)) for i,z in [(0,5.49),(1,7.1)]])
for e in [0,.25]:
 u=Part.makeBox(14.4+2*e,20,7.52+2*e,V(.375-e,55.5-e,5-e))
 d=Part.makeCylinder(7+e,20,V(21.875,55.2-e,10.6),V(0,1,0))
 for name,t,a in [('USB',u,s[35]),('DC',d,Part.makeCompound(s[19:35]))]:
  print(name,e,'base lid pcb neighbor',*[gap(t,b) for b in (s[0],s[1],s[10],a)])
print('done')
