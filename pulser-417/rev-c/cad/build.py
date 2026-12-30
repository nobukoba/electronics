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
L,W,H=39.2,28,14.4
x0,y0=1.8,1.6
dx,dy=35.7,24.8
zb,zt=5.25,6.85
holes=[(x0+x,W-y0-y) for x,y in pcb_holes]
def rounded(z,h):
    b=box(0,0,z,L,W,h)
    op=BRepFilletAPI_MakeFillet(b)
    e=TopExp_Explorer(b,TopAbs_EDGE)
    while e.More():
        bb=Bnd_Box()
        BRepBndLib.AddOptimal_s(e.Current(),bb)
        if bb.CornerMax().Z()-bb.CornerMin().Z()>h-.05:op.Add(1.7,TopoDS.Edge(e.Current()))
        e.Next()
    return op.Shape()
def make(mode):
    pcb=box(x0,y0,zb,dx,dy,1.6)
    base=cut(rounded(0,H),box(1.25,1,1.2,L-2.45,W-2,H))
    # No separate faceplate. The plain base and plain lid also fit both options.
    base=cut(base,box(-1,10,1.2 if mode=='sma' else 6.4,4,8,H))
    lid=rounded(H,1.3)
    if mode=='sma':
        lid=join(lid,box(0,10.3,8.5,1.25,7.4,H-8.5))
    cx=x0+placed['BT1'][2]
    parts={'cell-holder':join(pin(cx,14,zt,10.2,3.4),box(cx-8.3,2,zt,16.6,24,4.4))}
    # Drill the same five PTHs for either assembly option.
    from parts import padlist
    xj=x0+placed['J2'][2]
    for u,v,*_ in padlist('EPL_00_250_NTN'):
        pcb=cut(pcb,pin(xj+u,14-v,zb-1,.425,4))
    if mode=='sma':
        # 6.5 mm flange straddles board edge. Lower signal contact.
        parts.update(flange=box(x0-1.5,10.75,zb-.45-3.25,1.5,6.5,6.5),
          barrel=cut(pin(x0-9.5,14,zb-.45,3.15,8,(1,0,0)),pin(x0-9.6,14,zb-.45,2.3,2.2,(1,0,0))),
          tabsTop=box(x0,11,zt,4,6,.95),
          tabsBottom=box(x0,11,zb-.95,4,6,.95))
    else:
        lib=Path(os.getenv('KICAD10_3DMODEL_DIR',r'C:/Program Files/KiCad/10.0/share/kicad/3dmodels'))
        reader=STEPControl_Reader()
        assert reader.ReadFile(str(lib/'Connector_Coaxial.3dshapes/LEMO-EPL.00.250.NTN.step'))==IFSelect_RetDone
        reader.TransferRoots()
        t=gp_Trsf()
        t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.pi)
        t.SetTranslationPart(gp_Vec(xj,14,zt))
        parts['LEMO']=BRepBuilderAPI_Transform(reader.OneShape(),t,True).Shape()
    for ref,(key,_,x,y,ang) in placed.items():
        if ref in ('J1','J2','BT1'): continue
        w,d,h={'gate':(3.25,3.1,1.6),'10u':(2.2,1.5,1.55)}.get(key,(1.75,.95,1.0))
        if abs(ang)==90: w,d=d,w
        parts[ref]=box(x0+x-w/2,W-y0-y-d/2,zb-h,w,d,h)
    for i,(x,y) in enumerate(holes):
        base=join(base,pin(x,y,1.2,2.35,zb-1.2))
        base=cut(base,pin(x,y,1.1,.85,5))
        pcb=cut(pcb,pin(x,y,zb-.5,1.15,3))
        if x<x0+5:
            foot=pin(x,y,zt,2.35,H-zt)
        else:
            foot=cut(box(x-1.7,y-2.35,zt,4.05,4.7,H-zt),box(x-2,y-1.3,5,2,2.6,8))
        lid=join(lid,foot)
        lid=cut(lid,pin(x,y,4,1.3,13))
        parts[f'head{i}']=pin(x,y,H+1.3,2,1.6)
    assert min(y0-1,L-1.2-x0-dx,W-1-y0-dy)>.49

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
        if name not in ('base','lid','board'):
            continue
        suffix={'sma':{'lid':'sma'},'lemo':{'base':'lemo'}}[mode].get(name,'draft')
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
    
    # Vertical insertion of populated PCB with lid removed.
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
