import FreeCAD as F,Part,sys,os
from pathlib import Path
sys.path.insert(0,'.')
from outline import profile
V=F.Vector
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def check(a,b,name):
 v=abs(a.common(b).Volume);gap=a.distToShape(b)[0]
 print(name,round(v,6),round(gap,4),flush=True)
 assert v<1e-5
s=Part.read('../M62/case/M62-fit.step').Solids
base,lid=s[:2]
assert len(s)==36
pts=[V(x-2.875,51-y,5.5) for x,y in profile[1:-1]]
add=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,1.6))
usb=box(.575,52.65,5.26,14,20,7)
dc=Part.makeCylinder(7,15,V(21.875,53.8,10.6),V(0,1,0))
print('extra mm2',add.Volume/1.6)
print('old base collision mm3',add.common(base).Volume)
# New parting line allows the extension to drop vertically into the base.
transfer=base.common(box(.40,51.25,7.40,31.20,3,4))
base=base.cut(box(.07,50.70,5.2,31.88,3,6)).removeSplitter()
lid=lid.fuse(transfer).removeSplitter()
for n,a in [('base',base),('lid',lid)]:
 print(n,a.isValid(),len(a.Solids),a.optimalBoundingBox(),flush=True)
 assert a.isValid() and len(a.Solids)==1
 a.exportStep('case/'+n+'.step')
 check(a,add,'PCB extension-'+n)
 check(a,usb,'USB boot-'+n)
 check(a,dc,'DC boot-'+n)
check(base,lid,'halves')
print('standard boot interference mm3',add.common(usb).Volume,flush=True)
usb.translate(V(0,.85,0))
check(add,usb,'PCB-long USB boot')
usb.translate(V(0,-.85,0))
trim=box(-1,52.35,4,16.50,4,4)
trimmed=add.cut(trim)
check(trimmed,usb,'optional trim-standard boot')
print('trim mm2',(add.Volume-trimmed.Volume)/1.6)
check(add,dc,'PCB-DC boot')
check(add,Part.makeCompound(s[11:]),'PCB extension-components')
check(add,Part.makeCompound(s[2:10]),'PCB extension-hardware')
check(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,12)),base,'vertical drop')
s[:2]=[base,lid]
s[10]=s[10].fuse(add).removeSplitter()
assert s[10].isValid() and len(s[10].Solids)==1
Part.makeCompound(s).exportStep('case/M62R-fit.step')
