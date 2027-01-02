import FreeCAD as F,Part,MeshPart,math
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def cy(x,y,z,r,h):return Part.makeCylinder(r,h,V(x,y,z))
def nut(x,y):
 p=[V(x+2.175/math.cos(math.pi/6)*math.cos(a*math.pi/3),y+2.175/math.cos(math.pi/6)*math.sin(a*math.pi/3),1.8) for a in range(6)]
 return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,0,2.7))
def vol(a,b):return round(abs(a.common(b).Volume),6)
s=Part.read('../M62R/wide/wide-fit.step').Solids
pairs=[(x,y,x+dx,y+dy) for x,dx in [(-.625,-.8),(44.375,.8)] for y,dy in [(.25,-2),(48.75,1)]]
for i in range(2,10,2):
 a,b,x,y=min(pairs,key=lambda p:(p[0]-s[i].BoundBox.Center.x)**2+(p[1]-s[i].BoundBox.Center.y)**2)
 for j in (i,i+1):s[j].translate(V(x-a,y-b,0))
pcb=s[10]
for a,b,x,y in pairs:pcb=pcb.fuse(cy(a,b,5.5,1.26,1.6))
for e in [box(-4.875,-5.45,5.5,53.5,3.45,1.6),box(-4.875,-2,5.5,2,55.45,1.6),box(46.625,-2,5.5,2,55.45,1.6),box(-2.875,51,5.5,49.5,2.45,1.6)]:pcb=pcb.fuse(e)
for a,b,x,y in pairs:pcb=pcb.cut(cy(x,y,5,1.25,3))
s[10]=pcb.removeSplitter()
print('pcb',s[10].isValid(),len(s[10].Solids),s[10].optimalBoundingBox())
for i in range(2):
 z,h=(10.595,7.405) if i else (2,8.595)
 a=s[i]
 # extend back wall
 tail=box(-7.215,-7.95,z,58.18,5.45,h)
 tail=tail.makeFillet(2,[e for e in tail.Edges if abs(e.Length-h)<.001 and e.CenterOfMass.y<-7])
 a=a.fuse(tail).cut(box(-5.225,-5.9,3.5,54.2,5.77,12.1))
 for u,v,x,y in pairs:
  # replace original countersinks, pillars and nut traps
  if i:
   a=a.cut(cy(u,v,7,2.56,8.6)).fuse(cy(u,v,15.6,2.5,2.4))
   a=a.fuse(cy(x,y,7.1,2.15,9)).fuse(cy(x,y,9,2.55,7))
   a=a.cut(Part.makeCone(1.25,2.45,1.2,V(x,y,16.95))).cut(cy(x,y,17.7,2.3,1))
  else:
   a=a.fuse(cy(u,v,2,2.6,3.5)).cut(cy(u,v,4.85,3.76,.66))
   a=a.fuse(cy(x,y,2,3.25,3.5)).cut(nut(x,y))
  a=a.cut(cy(x,y,1,1.25,18))
 if not i:
  for x,w in [(-6.5,6.2),(31.8,18.45)]:a=a.fuse(box(x,53.1,2,w,2,8.595))
  a=a.cut(box(-5.125,-5.7,5.5,54,59.4,7.1)).cut(box(-5.125,53.35,5.21,54,.4,2.15))
  a=a.cut(box(-5.125,-5.7,5.21,54,1.1,.3))
 a=a.removeSplitter()
 print('half',i,a.isValid(),[(round(t.Volume,4)) for t in a.Solids],flush=True)
 s[i]=max(a.Solids,key=lambda t:t.Volume)
 for j in range(2,36):
  if not s[i].BoundBox.intersect(s[j].BoundBox):continue
  if vol(s[i],s[j]):print('collision',i,j,vol(s[i],s[j]),flush=True)
 s[i].exportStep(['base','lid'][i]+'.step')
print('halves',vol(s[0],s[1]))
Part.makeCompound(s).exportStep('fit.step')
