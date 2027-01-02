import FreeCAD as F, Part
V=F.Vector
s=Part.read('../M62S/fit.step').Solids
y=40.73
for i in [0,1,10]:
 a=s[i]
 p=a.common(Part.makeBox(80,60,30,V(-15,y-60,-1)))
 q=a.common(Part.makeBox(80,30,30,V(-15,y,-1)))
 q.translate(V(0,1.4,0))
 ex=[f.extrude(V(0,1.4,0)) for f in p.Faces if abs(f.BoundBox.YMin-y)<.00001 and abs(f.BoundBox.YMax-y)<.00001]
 print('section',i,len(ex),flush=True)
 a=p.multiFuse(ex+[q]).removeSplitter()
 print(i,a.isValid(),len(a.Solids),a.optimalBoundingBox(),flush=True)
 assert a.isValid() and len(a.Solids)==1
 s[i]=a.Solids[0]
 s[i].exportStep({0:'base',1:'lid',10:'board'}[i]+'.step')
for i in [*range(2,10),*range(19,36)]:
 if s[i].BoundBox.Center.y>y:s[i].translate(V(0,1.4,0))
Part.makeCompound(s).exportStep('fit.step')
for i in [0,1]:
 for j in range(i+1,36):
  if s[i].BoundBox.intersect(s[j].BoundBox):
   v=abs(s[i].common(s[j]).Volume)
   if v>1e-5:print('overlap',i,j,v)
for x,t in [(.05,9.5),(33,4.35),(35,.75),(35,1.83),(35,2.93)]:
 w,d=(1.3,2.1) if x<1 else ((2.1,1.3) if x==33 else (1.3,.85))
 a=Part.makeBox(w,d,1.3,V(x-2.875-w/2,52.4-t-d/2,7.1))
 print('component',x,t,[round(a.distToShape(s[j])[0],3) for j in [0,1,35]])
print('done')
