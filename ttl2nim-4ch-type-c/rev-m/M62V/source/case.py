import FreeCAD as F, Part, MeshPart, math
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def cyl(x,y,z,r,h):return Part.makeCylinder(r,h,V(x,y,z))
def hexagon(x,y,z,af,h):
 pts=[V(x+af/math.sqrt(3)*math.cos(j*math.pi/3),y+af/math.sqrt(3)*math.sin(j*math.pi/3),z) for j in range(6)]
 return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h))
def rnd(x,y,z,w,d,h,r,tail=False):
 a=box(x,y,z,w,d,h)
 return a.makeFillet(r,[e for e in a.Edges if abs(e.Length-h)<1e-5 and (not tail or e.CenterOfMass.y<y+.01)])
def log(*a):print(*a,flush=True)
s=Part.read('../M62U/fit.step').Solids
assert len(s)==36
xy=[(-2.025,-3.75),(-2.025,50.85),(45.775,-3.75),(45.775,50.85)]
pcb=s[10]
for x in [-1.425,45.175]:
 for y in [-1.75,51.15]:pcb=pcb.fuse(cyl(x,y,5.5,1.26,1.6))
for x in [-6.025,48.625]:pcb=pcb.fuse(box(x,-5.45,5.5,1.15,60.3,1.6))
pcb=pcb.fuse(box(-6.025,-7.75,5.5,55.8,2.3,1.6)).removeSplitter()
assert pcb.isValid() and len(pcb.Solids)==1
for j,(x,y) in enumerate(xy):
 pcb=pcb.cut(cyl(x,y,5,1.7,3))
 sh=cyl(x,y,1.1,1.5,14.25).fuse(Part.makeCone(1.5,3,1.5,V(x,y,15.35))).fuse(cyl(x,y,16.85,3,.25))
 for w,d in [(3,.56),(.56,3)]:sh=sh.cut(box(x-w/2,y-d/2,16.35,w,d,1))
 s[2+j*2]=sh.removeSplitter()
 s[3+j*2]=hexagon(x,y,2.1,5.5,2.4).cut(cyl(x,y,1.9,1.51,3))
s[10]=pcb
for i,name in enumerate(['base','lid']):
 a=s[i];old=a.Volume
 z,h=[(2,8.595),(10.595,7.405)][i]
 for ox in [-1.425,45.175]:
  for oy in [-1.75,51.15]:
   if i:
    a=a.cut(cyl(ox,oy,7.05,2.56,8.55)).fuse(cyl(ox,oy,15.6,2.48,2.4))
   else:a=a.fuse(cyl(ox,oy,2,2.6,3.5))
 a=a.fuse(rnd(-7.215,-10.25,z,58.18,5.5,h,3.2,True))
 a=a.cut(box(-5.65,-8.12,3.5,55.05,6.5,12.1))
 if not i:
  skirt=rnd(-7.215,-10.25,0,58.18,66.75,2.1,3.2).cut(box(-.30,54.9,-1,32.1,5,5))
  skirt=skirt.makeFillet(.74,[e for e in skirt.Edges if abs(e.Length-2.1)<.001 and -.31<e.CenterOfMass.x<31.81 and e.CenterOfMass.y>54.89])
  a=a.fuse(skirt).cut(rnd(3.9,-7.3,-1,35.95,59.3,2.8,4))
  a=a.cut(box(-10,-12,10.145,65,72,3))
  a=a.cut(box(-6.275,-8,5.5,56.3,63.1,7.5))
  a=a.cut(box(-6.275,-8,5.2,56.3,63.15,.3))
 else:
  a=a.cut(box(-6.275,-8,5.3,56.3,63.15,2.10))
  a=a.cut(box(-5.65,-8.12,7,55.05,8.82,8.6))
 log(name,'shell',a.isValid(),len(a.Solids))
 for x,y in xy:
  if i:
   post=cyl(x,y,7.1,3.38,5.55).fuse(Part.makeCone(3.38,4.00,3.15,V(x,y,12.65)))
   a=a.fuse(post)
   a=a.fuse(box(-6.46 if x<0 else 45.775,y-1.55,10.595,4.435,3.1,5.12))
   if y<0:a=a.fuse(box(x-1.6,-8.4,10.595,3.2,4.7,5.12))
   a=a.cut(cyl(x,y,6,1.75,13)).cut(Part.makeCone(1.75,3.25,1.5,V(x,y,15.6))).cut(cyl(x,y,17.1,3.25,2))
  else:
   a=a.fuse(cyl(x,y,0,4.10,4.9)).fuse(cyl(x,y,4.9,3.65,.60))
   a=a.fuse(box(-6.46 if x<0 else 45.775,y-1.5,2,4.435,3,2.9))
   a=a.cut(hexagon(x,y,-.5,5.85,5)).cut(cyl(x,y,4,1.75,2))
 a=a.removeSplitter()
 log(name,a.isValid(),len(a.Solids),a.optimalBoundingBox(),'volume mm3',round(old),round(a.Volume))
 assert a.isValid() and len(a.Solids)==1
 a.exportStep(name+'.step')
 s[i]=Part.read(name+'.step').Solids[0]
 mesh=MeshPart.meshFromShape(Shape=s[i],LinearDeflection=.035,AngularDeflection=.11,Relative=False)
 log(name,'mesh closed',mesh.isSolid());assert mesh.isSolid()
 mesh.write(name+'.stl')
Part.makeCompound(s).exportStep('fit.step')
log('generated')
