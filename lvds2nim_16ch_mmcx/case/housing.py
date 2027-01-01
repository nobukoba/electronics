import vtkmodules
from pathlib import Path
import math, csv, collections, struct
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Trsf,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone,BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE,TopAbs_SOLID
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.StlAPI import StlAPI_Writer
from OCP.STEPControl import STEPControl_Reader
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from pathlib import Path
lib=Path('C:/Program Files/KiCad/10.0/share/kicad/3dmodels')
def read(p):
 r=STEPControl_Reader();r.ReadFile(str(p));r.TransferRoots();return r.OneShape()
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False);return tuple(round(v,4) for p in (b.CornerMin(),b.CornerMax()) for v in (p.X(),p.Y(),p.Z()))

root=Path(__file__).resolve().parent
def box(*a):return BRepPrimAPI_MakeBox(gp_Pnt(*a[:3]),*a[3:]).Shape()
def axis(x,y,z):return gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1))
def cyl(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(axis(x,y,z),r,h).Shape()
def cone(x,y,z,a,b,h):return BRepPrimAPI_MakeCone(axis(x,y,z),a,b,h).Shape()
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def add(a,b):return BRepAlgoAPI_Fuse(a,b).Shape()
def move(s,x,y,z):
 t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(s,t,False).Shape()
def items(s,kind):
 e=TopExp_Explorer(s,kind)
 while e.More():yield e.Current();e.Next()
def group(*parts):
 b=BRep_Builder();c=TopoDS_Compound();b.MakeCompound(c)
 for s in parts:b.Add(c,s)
 return c
def vol(s):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(s,p);return p.Mass()
def prism(points,z,h):
 p=BRepBuilderAPI_MakePolygon()
 for x,y in points:p.Add(gp_Pnt(x,y,z))
 p.Close()
 return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,0,h)).Shape()
def hexagon(x,y,z,af,h):
 angle=0 if y>10 else math.radians(13.25 if x<50 else -13.25)
 return prism([(x+af/math.sqrt(3)*math.cos(angle+i*math.pi/3),y+af/math.sqrt(3)*math.sin(angle+i*math.pi/3)) for i in range(6)],z,h)
def save(s,name):
 w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs)
 assert w.Write(str(root/(name+'.step')))==IFSelect_RetDone
def mesh(s,name):
 BRepMesh_IncrementalMesh(s,.025,False,.12,True).Perform()
 w=StlAPI_Writer();w.ASCIIMode=False
 path=root/'jlc3dp'/(name+'.stl')
 assert w.Write(s,str(path))
 raw=path.read_bytes();edges=collections.Counter()
 for rec in struct.iter_unpack('<12fH',raw[84:]):
  pts=[rec[i:i+3] for i in (3,6,9)]
  assert len(set(pts))==3
  for a,b in zip(pts,pts[1:]+pts[:1]):edges[a,b]+=1
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 return (len(raw)-84)//50
# Capsule-shaped apertures. A longer gauge also checks the free path into the cavity.
def axial(x,y,z,r,h):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,-1,0)),r,h).Shape()
def mmcx(x):
 core=box(x-1.8,.9,0,3.6,3.6,4)
 barrel=axial(x,1.05,2.25,1.75,3.15)
 return cut(add(core,barrel),axial(x,.3,2.25,1.22,3))
def bank():
 return group(*[mmcx(8+6.6*i) for i in range(16)])
def jack():
 return cut(box(10.5,32.8,0,9,15,11),axial(15,48,5.5,3.1,12))
if __name__=='__main__':
 (root/'jlc3dp').mkdir(exist_ok=True)
 # Coordinates: KiCad X from left edge, Y from output edge, top of PCB z=0.
 def shell(z,h):
    a=box(-3.6,-3.6,z,122.2,54.35,h)
    fil=BRepFilletAPI_MakeFillet(a)
    for edge in items(a,TopAbs_EDGE):
        q=bounds(edge)
        if q[5]-q[2]>h-.001:fil.Add(4.5,TopoDS.Edge(edge))
    return fil.Shape()
 base=cut(shell(-7.6,6),box(-.6,-.6,-5,116.2,48.35,6))
 lid=cut(shell(-1.6,15.8),box(-.6,-.6,-2,116.2,48.35,13.6))
 holes=[(x,y) for x,y in [(2.1,5.35),(112.9,5.35),(3,43.15),(112,43.15)]]
 screws=[];nuts=[]
 for x,y in holes:
    base=add(base,cyl(x,y,-5.1,3.05,3.5))
    lid=add(lid,cyl(x,y,0,3.05,11.8))
    # Roof collars and side webs transfer load without widening PCB contacts.
    lid=add(lid,cyl(x,y,8.6,3.75,3.2))
    lid=add(lid,box(-1 if x<50 else x,y-1.2,2,1+min(x,115-x),2.4,9.9))
    # Reinforce lower hex socket without increasing the PCB support contact diameter.
    base=add(base,cyl(x,y,-5.25,4.4,3.05))
    if y<10: # clearance for the two outer MMCX solder joints
        base=cut(base,cyl(6.75 if x<50 else 108.25,3.95,-5.1,1.15,4))
    base=cut(base,hexagon(x,y,-8,5.35,4.7))
    base=cut(base,cyl(x,y,-8,1.48,8))
    # 90 deg seat, D5.60 at z=14.20, top of D5.0 head at 14.10
    lid=cut(lid,cone(x,y,12.65,1.25,3.20,1.95))
    # M2.5 x 20 JIS, simplified cross and minor thread geometry
    screw=add(cyl(x,y,-5.9,1.25,18.55),cone(x,y,12.65,1.25,2.5,1.25))
    screw=add(screw,cyl(x,y,13.9,2.5,.2))
    screw=cut(screw,box(x-1.35,y-.27,13.45,2.7,.54,.85))
    screw=cut(screw,box(x-.27,y-1.35,13.45,.54,2.7,.85))
    nut=cut(hexagon(x,y,-5.3,5,2),cyl(x,y,-5.6,1.25,2.6))
    screws.append(screw);nuts.append(nut)
    lid=cut(lid,cyl(x,y,-1,1.48,16))
 # Deep beam along the full output opening, above the 6 mm plug envelope.
 lid=add(lid,box(4.5,-.9,6.5,106,2.9,5.3))
 # top window and power plug clearance
 lid=cut(lid,box(50.3,46.15,-2,60,6,12.5))
 # Inner shoulders open down for vertical lid assembly.
 # DC socket 9 x 11, front y=48.95. USB shell 8.94 x 3.26, y=47.725.
 # Back the cutouts over the PCB, clear its top surface by 0.45.
 def pocket(x,y,z,w,h,r):
    tool=box(x-w/2,y,z-h/2,w,53-y,h)
    fil=BRepFilletAPI_MakeFillet(tool)
    for e in items(tool,TopAbs_EDGE):
        q=bounds(e)
        if q[4]-q[1]>1:fil.Add(r,TopoDS.Edge(e))
    fil.Build()
    return fil.Shape()
 lid=add(lid,box(27.8,45.95,.45,16.4,2.6,6.45))
 lid=cut(lid,box(31,45.4,-2,10,7,5.78))
 lid=add(lid,box(7.6,46.45,.45,14.8,2.1,11.4))
 lid=cut(lid,box(10,46.1,-2,10,7,13.5))
 # Bottom return under the DC face. Clear PCB edge by 0.4 and lid by 0.5.
 base=add(base,box(10.5,47.55,-3,9,1.6,2.55))
 # R1.15 outer relief, cut through the shell joint with the same tool.
 usb_relief=pocket(36,47.38,1.6,14.4,7.5,1.15)
 dc_relief=pocket(15,48.70,4.8,13.4,13.8,1.15)
 for tool in (usb_relief,dc_relief):
    lid=cut(lid,tool)
    base=cut(base,tool)
 gauges=[('IDC',box(51.3,50.45,-.65,58,17,10.4)),('USB',box(29.5,47.73,-1.45,13,16,6.1)),('DC',box(9,49.05,-.6,12,16,11.6))]
 lid=cut(lid,box(4.5,-4,-2,106,5,7.9))
 for i in range(16):
    x=8+i*6.6
    gauges.append(('MMCX%02d'%(i+1),axial(x,-2.11,2.25,3,18)))
 # Radiused vents. Keep channels 1 and 16 clear of screw columns.
 def vent(x,y,z,w,h):
    return add(add(box(x-1,y+1,z,2,w-2,h),cyl(x,y+1,z,1,h)),cyl(x,y+w-1,z,1,h))
 lid=cut(lid,group(*[vent(10+i*5,12,10,12,6) for i in range(20)]))
 base=cut(base,group(*[vent(10+i*5,9,-8,11,4) for i in range(20)]))
 def upright(x,y,side):
    def barrel(z):
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(1,0,0) if side else gp_Dir(0,1,0)),1,5).Shape()
    slot=box(x,y-1,3,5,2,5) if side else box(x-1,y,3,2,5,5)
    return add(add(slot,barrel(3)),barrel(8))
 lid=cut(lid,group(*[upright(x,y,True) for x in (-4.5,115) for y in (13,18,23,28,33)],
                    *[upright(x,47.15,False) for x in (25.15,46.8)]))
 seg={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg'}
 # One-piece digits, no leading zero. Stroke/depth 0.9. 
 import shapely as sh
 from shapely.geometry import box as rect
 import csv
 def letter(p):
    q=prism(list(p.exterior.coords)[:-1],13.30,1.2)
    for ring in p.interiors:q=cut(q,prism(list(ring.coords)[:-1],13.2,1.4))
    return q
 glyphs=[]
 bars=[(0,4.5,2.85,.9),(1.95,2.25,.9,3.15),(1.95,0,.9,3.15),(0,0,2.85,.9),(0,0,.9,3.15),(0,2.25,.9,3.15),(0,2.25,2.85,.9)]
 for i in range(16):
    text=str(i+1)
    x=8+6.6*i-(.3 if i==15 else 0)-(sum(.9 if d=='1' else 2.85 for d in text)+len(text)-1)/2
    for d in text:
        p=sh.union_all([rect(a,b,a+w,b+h) for k,(a,b,w,h) in zip('abcdefg',bars) if k in seg[d]]).simplify(.00001)
        from shapely.affinity import translate
        p=translate(p,x-p.bounds[0],5.45)
        glyphs.append(p)
        x=p.bounds[2]+1
 from typeface import make
 glyphs.extend(make())
 import itertools
 gap=min(a.distance(b) for a,b in itertools.combinations(glyphs,2))
 screws_gap=min(a.distance(sh.Point(x,y))-2.8 for a in glyphs for x,y in holes)
 print('gaps digits, screws',gap,screws_gap,flush=True)
 assert gap>.85 and screws_gap>.85
 lid=cut(lid,group(*[letter(p) for p in glyphs]))
 print('marked lid',bounds(lid),flush=True)

 pcb=move(read(root/'linked.step'),0,0,-1.5534)
 print("pcb bounds",bounds(pcb),flush=True)
 dc=move(jack(),0,1.15,0);rf=bank()
 fasteners=group(*screws,*nuts)
 save(fasteners,'fasteners')
 assembly=group(base,lid,pcb,rf,fasteners)
 for part in screws+nuts:assert BRepCheck_Analyzer(part).IsValid()
 assert bounds(fasteners)[2:3]==(-5.9,) and bounds(fasteners)[5]==14.1
 extra=[('screw-nut',group(*screws),group(*nuts)),('hardware-PCB',fasteners,pcb),('hardware-RF',fasteners,rf)]
 # Check expanded plug gauges as well as the original nominal sizes.
 for name,g in [('USB+0.30',box(29.2,47.43,-1.75,13.6,16,6.7)),('DC+0.30',box(8.7,48.75,-.9,12.6,16,12.2))]:
    for label,part in [('lid',lid),('base',base)]:extra.append((name+' '+label,g,part))
 for i,(s,n) in enumerate(zip(screws,nuts)):
    for tag,part in [('lid',lid),('base',base)]:
        extra.extend([(f'screw{i+1}-{tag}',s,part),(f'nut{i+1}-{tag}',n,part)])

 with open(root/'checks.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['pair','overlap_mm3'])
    for key,a,b in extra+[('shells',base,lid),('DC body',dc,lid),('MMCX lid',rf,lid),('MMCX base',rf,base),('board-base',pcb,base),('board-lid',pcb,lid)]+[(n+' '+label,g,part) for n,g in gauges for label,part in [('lid',lid),('base',base)]]+[(n+' next',g,h) for (n,g),(_,h) in zip(gauges[3:],gauges[4:])]:
        value=vol(BRepAlgoAPI_Common(a,b).Shape());print(key,value,flush=True)
        w.writerow([key,value]);assert abs(value)<1e-5
 for part,name in [(base,'tray'),(lid,'cover')]:
    assert BRepCheck_Analyzer(part).IsValid() and len(list(items(part,TopAbs_SOLID)))==1
    save(part,name);print(name,bounds(part),vol(part),mesh(move(part,3.6,3.6,7.6 if name=='tray' else 1.6),name),flush=True)
 save(assembly,'assembly')





