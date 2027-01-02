import FreeCAD as F,Part,MeshPart,sys,math
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def cy(x,y,z,r,h):return Part.makeCylinder(r,h,V(x,y,z))
def he(x,y,z,af,h):
 p=[V(x+af/math.sqrt(3)*math.cos(j*math.pi/3),y+af/math.sqrt(3)*math.sin(j*math.pi/3),z) for j in range(6)]
 return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,0,h))
def vert(a,h):return [e for e in a.Edges if abs(e.BoundBox.ZLength-h)<1e-5]
def rounded(x,y,z,w,d,h,r):
 a=box(x,y,z,w,d,h)
 return a.makeFillet(r,vert(a,h))
L=int(sys.argv[1])
z0,head,roof={18:(-1.5,17.45,3.15),16:(0,16.95,4.55)}[L]
xy=[(-2.025,-3.75),(-2.025,50.85),(45.775,-3.75),(45.775,50.85)]
s=Part.read('../original.step').Solids
assert len(s)==36
def save(i,a):
 a=a.removeSplitter()
 name=['base','lid'][i]
 print(name,len(a.Solids),a.isValid(),a.optimalBoundingBox(),'mm3',round(s[i].Volume,2),round(a.Volume,2))
 assert a.isValid() and len(a.Solids)==1
 a.exportStep(name+'.step')
 b=Part.read(name+'.step')
 assert len(b.Solids)==1 and b.isValid()
 s[i]=b.Solids[0]
 for ang in [.14,.11,.095]:
  m=MeshPart.meshFromShape(Shape=s[i],LinearDeflection=.025,AngularDeflection=ang,Relative=False)
  if m.isSolid():break
 print('closed STL',m.isSolid(),m.CountFacets)
 assert m.isSolid()
 m.write(name+'.stl')
# Preserve the existing split connector bores and rear power relief above the PCB seat.
cap=s[0].common(box(-9,-12,5.2,63,72,8)).cut(box(-6.275,-8,5.19,56.3,63.15,.32))
h=5.2-z0
a=rounded(-7.215,-10.25,z0,58.18,66.75,h,3.2).cut(box(-.30,54.9,-3,32.1,5,10))
a=a.makeFillet(.74,[e for e in vert(a,h) if -.31<e.CenterOfMass.x<31.81 and e.CenterOfMass.y>54.89])
a=a.makeFillet(.52,[e for e in a.Edges if e.BoundBox.ZMax<z0+.001])
a=a.cut(box(-.125,53.75,4.50,15.4,5,2))
# Rounded inside corners leave solid lands around the nut traps.
floor=z0+2.25
inner=box(-5.45,-8.35,floor,54.65,61.30,7)
for x,y in xy:
 block=box(x-6 if x<0 else x,y-6 if y<0 else y,-1,6,6,13)
 for t in (block,box(x-6 if x<0 else x,y-4.55,-1,6,9.10,13),box(x-4.55,y-6 if y<0 else y,-1,9.1,6,13),cy(x,y,-1,4.55,13)):
  inner=inner.cut(t)
inner=inner.removeSplitter()
inner=inner.makeFillet(1.25,vert(inner,7))
inner=inner.makeFillet(.72,[e for e in inner.Edges if e.BoundBox.ZMax<floor+.001])
a=a.cut(inner).fuse(cap)
for x,y in xy:
 a=a.fuse(cy(x,y,5.15,3.65,.35))
 a=a.cut(he(x,y,z0-.2,5.85,roof-z0+.2)).cut(cy(x,y,roof-.1,1.75,3))
# Bevel the outside entry of every nut trap.
edges=[e for e in a.Edges if e.BoundBox.ZMax<z0+.001 and abs(e.Length-5.85/math.sqrt(3))<.001]
assert len(edges)==24,len(edges)
a=a.makeChamfer(.24,edges)
save(0,a)
a=s[1]
for x,y in xy:
 # A rounded corner gusset ties the boss into both exterior walls.
 xlo,xhi=(x-3.88,x+3.60) if x<0 else (x-3.60,x+3.88)
 ylo,yhi=(y-4.78,y+3.68) if y<0 else (y-3.68,y+2.54)
 root=rounded(xlo,ylo,10.595,xhi-xlo,yhi-ylo,5.25,1.25)
 a=a.fuse(root).fuse(cy(x,y,10.595,3.65,5.25))
 a=a.fuse(cy(x,y,15.5,3.27,2.5))
 a=a.cut(cy(x,y,7,1.75,12))
 a=a.cut(Part.makeCone(1.75,3.25,1.50,V(x,y,head-1.5))).cut(cy(x,y,head,3.25,2))
save(1,a)
for j,(x,y) in enumerate(xy):
 sh=cy(x,y,head-L,1.5,L-1.75).fuse(Part.makeCone(1.5,3,1.5,V(x,y,head-1.75))).fuse(cy(x,y,head-.25,3,.25))
 for w,d in [(3,.56),(.56,3)]:sh=sh.cut(box(x-w/2,y-d/2,head-.75,w,d,1))
 s[2+j*2]=sh.removeSplitter()
 s[3+j*2]=he(x,y,roof-2.4,5.5,2.4).cut(cy(x,y,roof-2.5,1.51,3))
Part.makeCompound(s).exportStep('fit.step')
print('done')
