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
sma = '--sma' in sys.argv
printed = sma or '--mjf' in sys.argv
root = Path(__file__).resolve().parent
dest = root / ('sma' if sma else 'mjf' if printed else 'cnc')
dest.mkdir(exist_ok=True)
L,W,H = 41,28,12.6
x0,y0 = 13.5,1.6
dx,dy = 25.5,24.8
holes = list(product((15.8,37.0),(3.8,24.2)))
lid_holes = list(product((3.8,37.0),(3.8,24.2)))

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

if sma:
    # Rev A, top-view board coordinates have Y increasing toward the viewer.
    sys.path.insert(0,str(root.parent/'design'))
    from parts import parts as placed, holes as pcb_holes
    L,W,H=36,28,12.3
    x0,y0=2.1,1.6
    dx,dy=31.9,24.8
    holes=[(x0+x,W-y0-y) for x,y in pcb_holes]
    zb,zt=5.5,7.1
    pcb=box(x0,y0,zb,dx,dy,1.6)
    base=cut(box(0,0,0,L,W,H),box(1.5,1,1.2,L-2.7,W-2,H))
    base=cut(base,box(-1,9,1.35,4,10,12))
    lid=box(0,0,H,L,W,1.4)
    # 6.5 square flange x 1.5, barrel 8.0, PCB end at x0. Signal on B.
    parts={'cell-holder':join(pin(21.4,14,zt,10.2,3.4),box(13.1,2,zt,16.6,24,4.4)),
           'flange':box(.6,10.75,1.8,1.5,6.5,6.5),
           'barrel':pin(-7.4,14,5.05,3.125,8,(1,0,0)),
           'top-tabs':box(x0,11,zt,4,6,.95),
           'bottom-tabs':box(x0,11,zb-.95,4,6,.95)}
    for ref,(key,_,x,y,ang) in placed.items():
        if ref in ('J1','BT1'): continue
        w,d,h={'gate':(3.25,3.1,1.6),'10u':(2.2,1.5,1.55)}.get(key,(1.75,.95,1.0))
        if abs(ang)==90: w,d=d,w
        parts[ref]=box(x0+x-w/2,W-y0-y-d/2,zb-h,w,d,h)
    for i,(x,y) in enumerate(holes):
        base=join(base,pin(x,y,1.2,2.35,zb-1.2))
        base=cut(base,pin(x,y,1.4,.85,4.5))
        pcb=cut(pcb,pin(x,y,5,1.15,3))
        if x<10:
            foot=pin(x,y,zt,2.35,H-zt)
        else:
            foot=cut(box(x-1.7,y-2.35,zt,4.05,4.7,H-zt),box(x-2,y-1.3,6,2,2.6,7))
        lid=join(lid,foot)
        lid=cut(lid,pin(x,y,5,1.3,10))
        parts[f'head{i}']=pin(x,y,H+1.4,2,1.6)
else:
    # R1.5 pocket. Front web 1.5, other walls and floor 1.2.
    pocket=box(3,1.2,1.2,L-5.7,W-2.4,H)
    pocket=join(pocket,box(1.5,2.7,1.2,L-2.7,W-5.4,H))
    for x,y in product((3,L-2.7),(2.7,W-2.7)):
        pocket=join(pocket,pin(x,y,1.2,1.5,H))
    if printed:
        # No milling cutter radius at the back of the PCB.
        pocket=box(1.5,1,1.2,L-2.7,W-2,H)
    base=cut(box(0,0,0,L,W,H),pocket)
    base=cut(base,pin(-1,14,7,3.65 if printed else 3.6,4,(1,0,0)))
    lid=box(0,0,H,L,W,1.4)
    pcb=box(x0,y0,5,dx,dy,1)
    # Check the union of the cell and the retainer, including the pad envelope.
    parts={'cell-holder':join(pin(26.4,14,6,10.2,3.4),box(18.1,2,6,16.6,24,4.4)),
           'electronics':box(14.5,6.5,2,24,15,3),
           'nut':pin(1.5,14,7,5.2,4,(1,0,0)),
           'tail':pin(5.5,14,7,3.5,7.5,(1,0,0)),
           'nose':pin(-4,14,7,4,4,(1,0,0))}

    def support(body,x,y,height,depth):
        # Corner webs connect the posts to the nearest walls.
        start=x-2 if x>10 else 1.5
        end=x+2 if x<36 else L-1.2
        body=join(body,box(start,1.2 if y<14 else y,1.2,end-start,2.6,height-1.2))
        if x<10 or x>36:
            body=join(body,box(1.5 if x<10 else x,y-2,1.2,2.3 if x<10 else 2.8,4,height-1.2))
        body=join(body,pin(x,y,1.2,2,height-1.2))
        if printed:
            body=join(body,pin(x,y,1.2,2.35,height-1.2))
            if x==15.8:
                return body
        return cut(body,pin(x,y,height-depth,0.85 if printed else 0.8,depth+1))

    for i,(x,y) in enumerate(holes):
        base=support(base,x,y,5,3.8)
        pcb=cut(pcb,pin(x,y,4,1.15,3))
        if printed:
            # Lid feet clamp all four corners. Rear pair doubles as screw guides.
            foot=pin(x,y,6,2.35,6.6)
            if x<20:
                foot=cut(foot,box(x+1.7,y-3,5,2,6,9))
            else:
                foot=box(x-1.7,y-2.35,6,4.05,4.7,6.6)
                foot=cut(foot,box(x-2,y-1.3,5,2,2.6,8))
            lid=join(lid,foot)
        elif (x,y) in lid_holes:
            parts[f'spacer{i}']=cut(pin(x,y,6,2,6.6),pin(x,y,5,1.15,9))
        else:
            parts[f'head{i}']=pin(x,y,6,2,1.6)
    for i,(x,y) in enumerate(lid_holes):
        if (x,y) not in holes:
            base=support(base,x,y,H,5)
        if printed:
            lid=cut(lid,pin(x,y,5,1.3,10))
        else:
            lid=cut(lid,pin(x,y,H-1,1.15,4))
        parts[f'lidhead{i}']=pin(x,y,14,2,1.6)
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
    filename=str(dest/f'{name}-draft.step')
    if printed and name in ('base','lid'):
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
assert assembly.Write(str(dest/'fit-draft.step'))==IFSelect_RetDone
for n,m in combinations(parts,2):
    a,b=parts[n],parts[m]
    assert abs(volume(BRepAlgoAPI_Common(a,b).Shape()))<1e-6,(n,m)

if printed:
    gaps=(y0-1,W-1-y0-dy,L-1.2-x0-dx,x0-(1.5 if sma else 13))
    assert min(gaps)>=0.5
    print('OK PCB gaps',gaps)
    if not sma:
        sys.exit(0)
else:
    # Limit for the two rear PCB corners, measured along the pocket fillet radius.
    from math import hypot
    corner_clearance=1.5-hypot(x0+dx-(L-2.7),y0-2.7)
    assert corner_clearance > .18
    print("OK rear radial clearance",corner_clearance)
board=f"""(kicad_pcb (version 20221018) (generator pulser417)
 (general (thickness {1.6 if sma else 1}))
 (paper "A4")
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen")
 (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user))
 (setup (pad_to_mask_clearance 0))
 (net 0 "")
 (gr_rect (start 100 80) (end {100+dx} {80+dy})
 (stroke (width 0.05) (type default)) (fill none) (layer "Edge.Cuts"))
"""
for i,(x,y) in enumerate(holes,1):
    board+=f""" (footprint "Mechanical:NPTH_2.3" (layer "F.Cu") (at {100+x-x0:.2f} {80+y0+dy-y:.2f})
 (attr exclude_from_pos_files exclude_from_bom)
 (fp_text reference "H{i}" (at 0 {4 if y>14 else -4}) (layer "F.SilkS")
 (effects (font (size 1 1) (thickness 0.15))))
 (pad "" np_thru_hole circle (at 0 0) (size 2.3 2.3) (drill 2.3) (layers "*.Cu" "*.Mask")))
"""
(root.parent/'pcb'/('sma-outline.kicad_pcb' if sma else 'outline.kicad_pcb')).write_text(board+')\n',encoding='utf8')
print('STEP round trip and interference OK',dx,dy,holes)
