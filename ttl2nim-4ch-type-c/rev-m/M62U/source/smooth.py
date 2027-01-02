import FreeCAD as F,Part,MeshPart
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def shell(y,r,z,h):
 a=box(-7.215,49,z,58.18,y-49,h)
 return a.makeFillet(r,[e for e in a.Edges if abs(e.Length-h)<1e-5 and e.CenterOfMass.y>y-.01])
s=Part.read('../M62T/fit.step').Solids
assert len(s)==36
for i,name in enumerate(['base','lid']):
 z,h=[(2,8.595),(10.595,7.405)][i]
 outline=shell(56.5,3.2,z,h)
 pocket=box(-.30,54.9,0,32.1,5,21)
 outline=outline.cut(pocket)
 outline=outline.makeFillet(.74,[e for e in outline.Edges if abs(e.Length-h)<.00001 and -.31<e.CenterOfMass.x<31.81 and e.CenterOfMass.y>54.89])
 ext=outline.cut(shell(54.9,4,0,21))
 if not i:
  ext=ext.cut(box(-5.125,49,5.21,54,6.15,6))
 a=s[i].cut(box(-10,54.9,0,65,4,22)) if not i else s[i]
 a=a.fuse(ext)
 for x in (-7.215,50.165):
  a=a.fuse(box(x,-3,z,.8,2.8,h))
 rear=box(-7.215,-7.95,0,58.18,10,21)
 rear=rear.makeFillet(3.2,[e for e in rear.Edges if e.Length>20 and e.CenterOfMass.y< -7])
 a=a.cut(box(-8,-8,0,60,9,20).cut(rear)).removeSplitter()
 print(name,a.isValid(),len(a.Solids),a.optimalBoundingBox(),flush=True)
 assert a.isValid() and len(a.Solids)==1
 a.exportStep(name+'.step')
 s[i]=Part.read(name+'.step').Solids[0]
Part.makeCompound(s).exportStep('fit.step')
for i in (0,1):
 for j in range(i+1,36):
  if s[i].BoundBox.intersect(s[j].BoundBox):
   v=abs(s[i].common(s[j]).Volume)
   if v>1e-5:print('overlap',i,j,v,flush=True)
print('done')
