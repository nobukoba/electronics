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
sys.path.insert(0,str(root.parent/'design'))
from parts import parts as placed, holes as pcb_holes
dest=root
printed=True
L,W,H=45.5,28,12.2
x0,y0=14.3,1.6
dx,dy=29.5,24.8
zb,zt=3.9,5.5
axis=6.7
holes=[(x0+x,W-y0-y) for x,y in pcb_holes]
def axial(x,r,l):
    return pin(x,14,axis,r,l,(1,0,0))
def make(mode):
    pcb=box(x0,y0,zb,dx,dy,1.6)
    # Slot open at top, two 1.3 mm retaining lips. Panel captured by lid.
    base=cut(box(0,0,0,L,W,H),box(4.6,1,1.2,L-5.8,W-2,H))
    base=cut(base,box(-1,6,1.2,6,16,H))
    base=cut(base,box(1.3,2.7,1.2,2,22.6,H))
    lid=box(0,0,H,L,W,1.4)
    panel=box(1.5,3,1.2,1.6,22,10.75)
    # D-flat clearance allowance on PA12. Fit on real connector before ordering batch.
    r,flat=(3.4,2.9) if mode=='sma' else (3.65,2.95)
    cutter=cut(axial(0,r,5),box(-1,14+flat,0,7,8,H))
    panel=cut(panel,cutter)
    cx=x0+placed['BT1'][2]
    j=x0+placed['J1'][2]
    parts={'cell-holder':join(pin(cx,14,zt,10.2,3.4),box(cx-8.3,2,zt,16.6,24,4.4)),
           'ufl-mated':box(j-3.4,12.4,zt,4.95,3.2,2.5),
           'panel-'+mode:panel}
    # Keep thread, nuts and termination as separate conservative volumes.
    sma=mode=='sma'
    nose=-9.6 if sma else -3.2
    end=7.7 if sma else 11.8
    thread=cut(axial(1.5,r-.15,1.6),box(0,14+flat-.15,0,6,8,H))
    parts.update(thread=thread,nose=axial(nose,3.18 if sma else 4,1.5-nose),
                 back=axial(3.1,4.7 if sma else 5.15,2.8),
                 terminal=axial(5.9,1.4 if sma else 3.5,end-5.9),
                 coax=axial(end,.565,j-3.4-end))
    if sma:
        parts['locknut']=cut(axial(-1.6,4.7,3.1),axial(-2,3.2,4))
    for ref,(key,_,x,y,ang) in placed.items():
        if ref in ('J1','BT1'): continue
        w,d,h={'gate':(3.25,3.1,1.6),'10u':(2.2,1.5,1.55)}.get(key,(1.75,.95,1.0))
        if abs(ang)==90: w,d=d,w
        parts[ref]=box(x0+x-w/2,W-y0-y-d/2,zb-h,w,d,h)
    for i,(x,y) in enumerate(holes):
        base=join(base,pin(x,y,1.2,2.35,zb-1.2))
        base=cut(base,pin(x,y,1.0,.85,4))
        pcb=cut(pcb,pin(x,y,3,1.15,3))
        if x<x0+5:
            foot=pin(x,y,zt,2.35,H-zt)
        else:
            foot=cut(box(x-1.7,y-2.35,zt,4.05,4.7,H-zt),box(x-2,y-1.3,5,2,2.6,8))
        lid=join(lid,foot)
        lid=cut(lid,pin(x,y,4,1.3,10))
        parts[f'head{i}']=pin(x,y,H+1.4,2,1.6)
    assert min(y0-1,L-1.2-x0-dx,W-1-y0-dy)>.49
    assert j-3.4-end>3
    print(mode,'clear coax span',j-3.4-end,'mm')
    parts.update(base=base,lid=lid,board=pcb)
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
        if name not in ('base','lid','board','panel-'+mode):
            continue
        filename=str(dest/f'{name}-draft.step')
        if printed and name in ('base','lid','panel-'+mode):
            from OCP.BRepMesh import BRepMesh_IncrementalMesh
            from OCP.StlAPI import StlAPI_Writer
            import struct
            from collections import Counter
            mesh=BRepMesh_IncrementalMesh(s,0.015,False,0.14,True)
            assert mesh.IsDone()
            stl=StlAPI_Writer()
            stl.ASCIIMode=False
            out=dest/f'{name}-draft.stl'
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
    
    # Simultaneous vertical insertion of PCB and harness with lid removed.
    from OCP.gp import gp_Trsf,gp_Vec
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    for lift in (.5,3,6,10):
        t=gp_Trsf()
        t.SetTranslation(gp_Vec(0,0,lift))
        for key,obj in parts.items():
            if key in ('lid','base') or key.startswith('head'): continue
            lifted=BRepBuilderAPI_Transform(obj,t,True).Shape()
            assert abs(volume(BRepAlgoAPI_Common(base,lifted).Shape()))<1e-6,(key,lift)
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(dest/f'fit-{mode}.step'))==IFSelect_RetDone
    reader.TransferRoots()
    assert abs(volume(reader.OneShape())-sum(volume(s) for s in parts.values()))<.01
    print(mode, 'PASS',len(parts),'solids')
for variant in ('sma','lemo'):
    make(variant)
