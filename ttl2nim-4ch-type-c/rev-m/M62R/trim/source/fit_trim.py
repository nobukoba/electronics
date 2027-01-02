import FreeCAD as F,Part,csv
V=F.Vector
s=Part.read('../case/M62R-fit.step').Solids
assert len(s)==36
for i,a in enumerate(s):
 if a.BoundBox.YMax>51:print(i,a.optimalBoundingBox())
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
board=s[10];shell=Part.makeCompound(s[25:27])
dc=Part.makeCylinder(7,15,V(21.875,53.8,10.6),V(0,1,0))
def plug(x,y,z):return box(.575+x,52.65+y,5.26+z,14,20,7)
def gap(a,b):return round(a.distToShape(b)[0],5)
def overlap(a,b):return round(abs(a.common(b).Volume),6)
with open('sweep.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('cut_mm residual_mm shell_setback_mm plug_gap_mm boot_0.2_closer_mm cutter_shell_gap_mm collision_mm3'.split())
 for k in [0,.55,.65,.70,.75,.8,.85,.90,.95,1.0]:
  tool=box(-1,53.20-k,4,16.5,4,5)
  b=board.cut(tool).removeSplitter()
  assert b.isValid() and len(b.Solids)==1
  row=[k,round(2.2-k,3),round(.95-k,3),gap(b,plug(0,0,0)),gap(b,plug(0,-.2,0)),gap(tool,shell),overlap(b,plug(0,0,0))]
  print(row,flush=True);w.writerow(row)
  if k==.85:
   s[10]=b
   assert abs(board.Volume-b.Volume-11.3425*1.6)<.001
   for i in [0,1,35]:
    print('overlap',i,overlap(b,s[i]));assert overlap(b,s[i])==0
   print('dc boot',gap(b,dc))
   for x in (-.2,.2):
    for z in (-.2,.2):
     u=plug(x,-.2,z)
     print('combined offset',x,-.2,z,'to board,base,lid,dc boot',*[gap(u,a) for a in (b,s[0],s[1],dc)],flush=True)
   Part.makeCompound(s).exportStep('M62R-trim-fit.step')
   b.exportStep('M62R-trim-mechanical.step')
