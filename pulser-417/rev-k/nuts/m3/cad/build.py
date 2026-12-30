"""Generate mechanical drafts only. All coordinates in mm, front at x=0."""
from pathlib import Path
from itertools import product, combinations
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

import sys
def box(x,y,z,a,b,c):
    return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,c).Shape()

def pin(x,y,z,r,h,axis=(0,0,1)):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(*axis)),r,h).Shape()

def cut(a,b):
    return BRepAlgoAPI_Cut(a,b).Shape()

def join(a,b):
    return BRepAlgoAPI_Fuse(a,b).Shape()

def volume(s):
    p=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,p)
    return p.Mass()


root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[2]/'design'))
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
def hexagon(x,y,z,af,h):
    p=BRepBuilderAPI_MakePolygon()
    for i in range(6):
        theta=math.radians(30+i*60)
        p.Add(gp_Pnt(x+af/math.sqrt(3)*math.cos(theta),y+af/math.sqrt(3)*math.sin(theta),z))
    p.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,0,h)).Shape()
def nut(x,y,seat,af,h,r):
    # Test insertion and rotational stop before building the threaded envelope.
    assert af < af+.30 < 2*af/math.sqrt(3)
    return cut(hexagon(x,y,seat-h,af,h),pin(x,y,seat-h-.1,r,h+.2))
from parts import parts as placed, holes as pcb_holes
import os,math
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf,gp_Vec,gp_Ax1
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
dest=root/'fit'
dest.mkdir(exist_ok=True)
printed=True
L,W=41,29
x0,y0=1.5,1.6
dx,dy=31,25.8
zb,zt=3.5,5.1
holes=[(x0+x,W-y0-y) for x,y in pcb_holes]
def rounded(z,h):
    b=box(0,0,z,L,W,h)
    op=BRepFilletAPI_MakeFillet(b)
    e=TopExp_Explorer(b,TopAbs_EDGE)
    while e.More():
        bb=Bnd_Box()
        BRepBndLib.AddOptimal_s(e.Current(),bb)
        if bb.CornerMax().Z()-bb.CornerMin().Z()>h-.05:op.Add(.70 if bb.CornerMin().X()>40 else 1.7,TopoDS.Edge(e.Current()))
        e.Next()
    return op.Shape()
def make(mode):
    H=12.30 if mode=="sma" else 12.65
    pcb=box(x0,y0,zb,dx,dy,1.6)
    # Rear fastening strip starts behind the PCB.
    base=cut(rounded(0,zt),box(1,1,1.2,32,W-2,6))
    base=cut(base,box(-1,10.7,1.65 if mode=='sma' else 4.7,4,8.6,6))
    lid=cut(rounded(zt,H+1.35-zt),box(1,1,zt-1,31.9,W-2,H-zt-.6))
    lid=cut(lid,box(-1,10.55,4,12,8.9,(9.45 if mode=='sma' else 12.65)-4))
    # Engage each front tab with a 1.6 mm forward translation.
    for y in (5.4,24.1):
        base=join(base,box(0,y-3.25,5,1.25,6.5,4.6))
        base=cut(base,box(-1,y-2.45,6.05,4,4.9,2.15))
        lid=cut(lid,box(-1,y-3.6,5,2.65,7.2,4.95))
        lid=join(lid,box(1.9,y-2.15,zt,4.6,4.3,H-zt))
        lid=join(lid,box(.1,y-2,6.45,2,4,1.35))
    # Switch finger recess, open to the split line.
    sx=x0+placed['SW1'][2]
    sy=W-y0-placed['SW1'][3]
    # Finger relief at the lower edge. Keep the native switch and PCB fixed.
    base=cut(base,box(sx-5,-1,1.2,10,2.1,H))
    base=cut(base,pin(sx,1.3-9,-1,9,3))
    # O and I on the side, as seen looking at the switch, connector at left.
    base=cut(base,cut(pin(sx-6.5,-.1,3,.94,.45,(0,1,0)),pin(sx-6.5,-.2,3,.46,1,(0,1,0))))
    base=cut(base,box(sx+6.25,-.1,2,.55,.45,2))
    cx=x0+placed['BT1'][2]
    parts={'cell-holder':join(pin(cx,15,zt,10.2,3.4),box(cx-8.3,3,zt,16.6,24,4.4))}
    # Drill the same five PTHs for either assembly option.
    from parts import padlist
    xj=x0+placed['J1'][2]
    for u,v,*_ in padlist('J1_EDGE_EPL'):
        pcb=cut(pcb,pin(xj+u,15-v,zb-1,.425,4))
    if mode=='sma':
        # C496550, origin at the LEMO centre pad on F.Cu.
        # 1.70 slot against 1.60 board, signal resting on F.Cu.
        face=-4.1
        axis=(1,0,0)
        body=box(face-1.5,-3.25,-2.77,1.5,6.5,6.5)
        body=join(body,pin(face-9.5,0,.48,2.72,8.05,axis))
        for i in range(6):
            body=join(body,pin(face-8.65+i*.70556,0,.48,3.125,.47,axis))
        body=cut(body,pin(face-9.6,0,.48,2.3,2,axis))
        body=join(body,pin(face-.1,0,.48,.48,2.9,axis))
        for y in (-2.55,2.55):
            for z in (-2.6,0):
                body=join(body,box(face-.1,y-.45,z,4.1,.9,.9))
        t=gp_Trsf()
    else:
        lib=Path(os.getenv('KICAD10_3DMODEL_DIR',r'C:/Program Files/KiCad/10.0/share/kicad/3dmodels'))
        reader=STEPControl_Reader()
        assert reader.ReadFile(str(lib/'Connector_Coaxial.3dshapes/LEMO-EPL.00.250.NTN.step'))==IFSelect_RetDone
        reader.TransferRoots()
        body=reader.OneShape()
        t=gp_Trsf()
        t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.pi)
    t.SetTranslationPart(gp_Vec(xj,15,zt))
    parts[mode]=BRepBuilderAPI_Transform(body,t,True).Shape()
    for ref,(key,_,x,y,ang) in placed.items():
        if ref in ('J1','J2','BT1'): continue
        if ref=='SW1':
            # Include locating pegs and check the full actuator travel.
            sw=box(sx-3.4,sy-1.4,zb-1.4,6.8,2.8,1.4)
            for u in (-1.5,1.5):
                pcb=cut(pcb,pin(sx+u,sy,zb-.1,.45,2))
                sw=join(sw,pin(sx+u,sy,zb-.1,.375,.65))
            sweep=box(sx-1.45,sy-2.85,zb-1.25,2.9,1.5,1)
            for obj in [base,lid,pcb]:
                assert abs(volume(BRepAlgoAPI_Common(sweep,obj).Shape()))<1e-7
            # A 4 mm round gauge can approach the native lever at either end.
            tip=sy-2.85
            assert abs(tip-.55)<1e-6
            for u in (-.8,0,.8):
                probe=pin(sx+u,-3,zb-.75,2,3+tip,(0,1,0))
                for obj in (base,lid,pcb,sw):
                    assert abs(volume(BRepAlgoAPI_Common(probe,obj).Shape()))<1e-7
            print('SW1 PASS: 1.6 mm travel, 4 mm gauge, relief depth 1.30 mm')
            parts[ref]=join(sw,box(sx-1.45,sy-2.85,zb-1.25,1.3,1.5,1))
            continue
        w,d,h={'od':(2.7,2.15,1.2),'gate':(3.25,3.1,1.6),'10u':(2.2,1.5,1.55)}.get(key,(1.75,.95,1.0))
        if abs(ang)==90: w,d=d,w
        parts[ref]=box(x0+x-w/2,W-y0-y-d/2,zb-h,w,d,h)
    # Z=0 is the floor exterior. All dimensions are in mm.
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
    def cone(x,y,z,r0,r1,h):
        return BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r0,r1,h).Shape()
    # Retain the four original PCB holes. Use shallow locating pins, not screws.
    for x,y in holes:
        base=join(base,pin(x,y,1.15,2.55,zb-1.15))
        base=join(base,pin(x,y,3.4,.85,1.35))
        pcb=cut(pcb,pin(x,y,zb-.5,1.15,3))
    mounts=[(37.,7.25),(37.,21.75)]
    top=12.45
    seat=3.20
    assert 0 < top-12 < seat-2.4
    for i,(x,y) in enumerate(mounts):
        # M3 x 12, head diameter 6, height 1.75 including rim.
        base=cut(base,pin(x,y,-1,1.75,8))
        base=cut(base,hexagon(x,y,-.1,5.8,seat+.1))
        lid=cut(lid,pin(x,y,4,1.75,12))
        lid=cut(lid,cone(x,y,top-1.6,1.65,3.2,1.55))
        lid=cut(lid,pin(x,y,top-.15,3.35,3))
        screw=join(pin(x,y,top-12,1.5,10.30),cone(x,y,top-1.75,1.5,3,1.5))
        screw=join(screw,pin(x,y,top-.25,3,.25))
        for w,d in ((.7,3.6),(3.6,.7)):
            screw=cut(screw,box(x-w/2,y-d/2,top-.8,w,d,1))
        parts[f'head{i}']=screw
        parts[f'nut{i}']=nut(x,y,seat,5.5,2.4,1.5)
    assert min(y0-1,L-1-x0-dx,W-1-y0-dy)>.49

    parts.update(base=base,lid=lid,board=pcb)
    if mode=='sma':
        # Radiall SMA p.8-7: A(max) plus Q(max) from tip to nut rim.
        # A solid sweep encloses every clocking and approach along the mating axis.
        from OCP.BRepExtrema import BRepExtrema_DistShapeShape
        report=['scenario,diameter_mm,reach_mm,base_gap_mm,lid_gap_mm,pcb_gap_mm,min_gap_mm']
        for label,radius,reach in [('AF8',8/math.sqrt(3),3.43+1.98),('oversize',5,6.0)]:
            end=xj-13.6+reach
            tool=pin(-25,15,zt+.48,radius,25+end,(1,0,0))
            gaps=[]
            for obj in [base,lid,pcb]+[parts[f'head{i}'] for i in range(2)]:
                assert abs(volume(BRepAlgoAPI_Common(tool,obj).Shape()))<1e-7
                dist=BRepExtrema_DistShapeShape(tool,obj)
                assert dist.IsDone()
                gaps.append(dist.Value())
            assert min(gaps)>1.0,gaps
            print(label,'clearance',gaps)
            report.append(label+','+','.join(f'{v:.4f}' for v in [2*radius,reach,*gaps[:3],min(gaps)]))
        (root/'nut-check.csv').write_text('\n'.join(report)+'\n')
        scene=STEPControl_Writer()
        for shape in [base,lid,pcb,parts[mode],cut(tool,pin(-26,15,zt+.48,3.25,30,(1,0,0)))]:
            assert scene.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone
        assert scene.Write(str(dest/'nut-sweep.step'))==IFSelect_RetDone
    # Check that the nut fits vertically, but cannot turn through 30 degrees.
    for key,obj in parts.items():
        if not key.startswith('nut'):continue
        x,y=(mounts if len([k for k in parts if k.startswith('nut')])==2 else holes)[int(key[-1])]
        t=gp_Trsf()
        t.SetTranslation(gp_Vec(0,0,-.75))
        assert abs(volume(BRepAlgoAPI_Common(base,BRepBuilderAPI_Transform(obj,t,True).Shape()).Shape()))<1e-7
        t.SetRotation(gp_Ax1(gp_Pnt(x,y,0),gp_Dir(0,0,1)),math.pi/6)
        assert volume(BRepAlgoAPI_Common(base,BRepBuilderAPI_Transform(obj,t,True).Shape()).Shape())>.001
    assembly=STEPControl_Writer()
    for name,s in parts.items():
        assert BRepCheck_Analyzer(s).IsValid() and volume(s)>0
        if printed:
            from OCP.TopExp import TopExp_Explorer
            from OCP.TopAbs import TopAbs_SOLID
            solids=TopExp_Explorer(s,TopAbs_SOLID)
            assert solids.More()
            solids.Next()
            assert not solids.More(),name
        assert assembly.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
        if name not in ('base','lid','board'):
            continue
        suffix=mode if name!='board' else 'common'
        filename=str(dest/f'{name}-{suffix}.step')
        if printed and name in ('base','lid'):
            from OCP.BRepMesh import BRepMesh_IncrementalMesh
            from OCP.StlAPI import StlAPI_Writer
            import struct
            from collections import Counter
            mesh=BRepMesh_IncrementalMesh(s,0.015,False,0.14,True)
            assert mesh.IsDone()
            stl=StlAPI_Writer()
            stl.ASCIIMode=False
            out=dest/f'{name}-{suffix}.stl'
            assert stl.Write(s,str(out))
            data=out.read_bytes()
            edges=Counter()
            for tri in struct.iter_unpack('<12fH',data[84:]):
                a,b,c=tri[3:6],tri[6:9],tri[9:12]
                assert len({a,b,c})==3
                edges.update(((a,b),(b,c),(c,a)))
            assert edges and all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
            print('OK closed STL',name,len(edges)//3)
        w=STEPControl_Writer()
        assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
        assert w.Write(filename)==IFSelect_RetDone
        reader=STEPControl_Reader()
        assert reader.ReadFile(filename)==IFSelect_RetDone
        reader.TransferRoots()
        assert abs(volume(reader.OneShape())-volume(s))<0.01
    assert assembly.Write(str(dest/f'fit-{mode}.step'))==IFSelect_RetDone
    for n,m in combinations(parts,2):
        a,b=parts[n],parts[m]
        assert abs(volume(BRepAlgoAPI_Common(a,b).Shape()))<1e-6,(n,m)
    
    # Lower the lid behind its final position and slide towards the coax jack.
    for shift,lift in [(1.6,5),(1.6,2),(1.6,.5)]+[(i*.2,0) for i in range(1,9)]:
        t=gp_Trsf()
        t.SetTranslation(gp_Vec(shift,0,lift))
        moved=BRepBuilderAPI_Transform(lid,t,True).Shape()
        for key,obj in parts.items():
            if key=='lid' or key.startswith(('head','nut')):continue
            assert abs(volume(BRepAlgoAPI_Common(moved,obj).Shape()))<1e-6,(key,shift,lift)
    # Vertical insertion of populated PCB with lid removed.
    for lift in (.5,3,6,10):
        t=gp_Trsf()
        t.SetTranslation(gp_Vec(0,0,lift))
        for key,obj in parts.items():
            if key in ('lid','base') or key.startswith(('head','nut')): continue
            lifted=BRepBuilderAPI_Transform(obj,t,True).Shape()
            assert abs(volume(BRepAlgoAPI_Common(base,lifted).Shape()))<1e-6,(key,lift)
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(dest/f'fit-{mode}.step'))==IFSelect_RetDone
    reader.TransferRoots()
    assert abs(volume(reader.OneShape())-sum(volume(s) for s in parts.values()))<.01
    print(mode, 'PASS',len(parts),'solids')
if __name__=='__main__':
    for variant in ('sma','lemo'):
        make(variant)
