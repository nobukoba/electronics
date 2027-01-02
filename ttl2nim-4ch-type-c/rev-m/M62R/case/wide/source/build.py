import FreeCAD as F,Part,MeshPart,csv,os,sys
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def gap(a,b):return round(a.distToShape(b)[0],5)
def vol(a,b):return round(abs(a.common(b).Volume),6)
s=Part.read('M62R-fit.step').Solids
assert len(s)==36 and abs(s[10].BoundBox.XLength-49.5)<.001
board=s[10]; metal=Part.makeCompound(s[2:10])
usb=Part.makeCompound(s[20:35]);dc=s[35]
# USB outer relief only, leaving the original housing shoulder and inner opening.
cut=box(-.125,52.35,4.50,15.4,3,8.52)
cut=cut.makeFillet(.45,[e for e in cut.Edges if abs(e.Length-3)<1e-6])
throat=box(2.705,51.13,6.72,9.74,1.35,4.08)
throat=throat.makeFillet(1.22,[e for e in throat.Edges if abs(e.Length-1.35)<1e-6])
cut=cut.fuse(throat)
print('tool to hardware',gap(cut,metal))
old=s[:2]
for i,name in enumerate(['base','lid']):
 a=old[i].cut(cut).removeSplitter()
 print(name,'volume removed',round(old[i].Volume-a.Volume,5),'bbox',a.optimalBoundingBox())
 assert a.isValid() and len(a.Solids)==1
 a.exportStep('wide-'+name+'.step')
 b=Part.read('wide-'+name+'.step')
 m=MeshPart.meshFromShape(Shape=b,LinearDeflection=.035,AngularDeflection=.20,Relative=False)
 print('STEP',len(b.Solids),b.isValid(),'STL closed',m.isSolid())
 assert len(b.Solids)==1 and b.isValid() and m.isSolid()
 m.write('wide-'+name+'.stl')
 s[i]=b
 for lab,o in [('pcb',board),('usb',usb),('dc',dc),('screws',metal)]:
  ov=vol(b,o);print(name,lab,ov,gap(b,o));assert ov<1e-5
print('halves',vol(*s[:2]));assert vol(*s[:2])<1e-5
Part.makeCompound(s).exportStep('wide-fit.step')
# Measure actual remaining material parallel to insertion at shoulder and below pocket.
walls=[a.common(box(-4,49,1,24,6,18)) for a in s[:2]]
for x,z in [(7.575,4.49),(7.575,4.7),(.8,8.76),(2.4,8.76),(13,8.76),(14.4,8.76),(7.575,11),(7.575,12.95),(15.4,9),(16,9)]:
 print('section X Z',x,z,[(round(e.BoundBox.YMin,3),round(e.BoundBox.YMax,3)) for a in walls for e in a.common(Part.makeLine(V(x,49,z),V(x,54,z))).Edges])
