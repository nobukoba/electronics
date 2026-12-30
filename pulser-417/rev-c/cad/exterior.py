"""External CAD study only. mm, connector axes along X, case front x=0."""
from pathlib import Path
from itertools import combinations
import json,gzip,base64
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_EDGE,TopAbs_FACE,TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
here=Path(__file__).resolve().parent
def explore(s,k):
    it=TopExp_Explorer(s,k)
    while it.More():
        yield it.Current()
        it.Next()
def volume(s):
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,g)
    return g.Mass()
def box(x,y,z,a,b,c):
    return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,c).Shape()
def tube(x,r,l):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,14,7),gp_Dir(1,0,0)),r,l).Shape()
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def cyl(x,y,z,r,h):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
def fillet(s,r):
    tool=BRepFilletAPI_MakeFillet(s)
    for e in explore(s,TopAbs_EDGE): tool.Add(r,TopoDS.Edge(e))
    return tool.Shape()
def loadstep(p):
    rd=STEPControl_Reader()
    assert rd.ReadFile(str(p))==IFSelect_RetDone
    rd.TransferRoots()
    return list(explore(rd.OneShape(),TopAbs_SOLID))
def build(mode):
    # Common case envelope. Opening and socket are provisional.
    body=cut(fillet(box(0,0,0,39,28,12.35),1.25),box(1.6,1.4,1.4,36,25.2,13))
    body=cut(body,tube(-1,3.85,4))
    lid=fillet(box(0,0,12.35,39,28,1.65),.45)
    parts=[('18394b',body)]
    for x in (5,35):
        for y in (4,24):
            lid=cut(lid,cyl(x,y,12,1.15,3))
            head=cyl(x,y,14,1.92,.9)
            head=cut(head,box(x-1.25,y-.24,14.39,2.5,.48,1))
            head=cut(head,box(x-.24,y-1.25,14.39,.48,2.5,1))
            parts.append(('778692',head))
    parts.append(('27536a',lid))
    # Ring is a cosmetic shoulder of the selected jack, not a panel.
    def ring(x,l,r,bore,color):
        parts.append((color,cut(tube(x,r,l),tube(x-.1,bore,l+.2))))
    if mode=='sma':
        ring(-1.35,1.35,4.5,2.32,'be873e')
        ring(-8,6.65,2.8,2.32,'d49b42')
        for i in range(9):ring(-7.65+.70*i,.43,3.165,2.8,'efb95a')
        ring(-6.25,6.25,2.32,.64,'f4eee1')
        ring(-6.18,6.18,.64,.32,'be873e')
    else:
        ring(-5.5,5.5,3.5,2.74,'abbac2')
        ring(-5.5,.65,3.77,3.5,'ced7dc')
        ring(-1.45,1.45,4.1,3.5,'9aadb6')
        ring(-2.2,2.2,2.74,.62,'202832')
        ring(-3.15,3.15,.62,.31,'d69a46')
    out=here/('concept-'+mode+'.step')
    wr=STEPControl_Writer()
    for col,s in parts:
        assert BRepCheck_Analyzer(s).IsValid() and volume(s)>0
        assert wr.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
    for (_,a),(_,b) in combinations(parts,2):
        assert abs(volume(BRepAlgoAPI_Common(a,b).Shape()))<1e-6
    assert wr.Write(str(out))==IFSelect_RetDone
    model=loadstep(out)
    assert len(parts)==len(model)
    assert all(abs(volume(a)-volume(b))<.001 for (_,a),b in zip(parts,model))
    print(mode,len(model),'STEP solids OK',flush=True)
    return list(zip([c for c,s in parts],model))
def mesh(parts):
    data=[]
    for color,s in parts:
        if not color:continue
        BRepMesh_IncrementalMesh(s,.025,False,.19,True)
        triangles=[]
        for face in explore(s,TopAbs_FACE):
            f=TopoDS.Face(face)
            loc=TopLoc_Location()
            m=BRep_Tool.Triangulation_s(f,loc)
            pts=[[round(x,4) for x in m.Node(i).Transformed(loc.Transformation()).Coord()] for i in range(1,m.NbNodes()+1)]
            for i in range(1,m.NbTriangles()+1):
                a,b,c=m.Triangle(i).Get()
                if f.Orientation()==TopAbs_REVERSED:b,c=c,b
                triangles.extend(pts[a-1]+pts[b-1]+pts[c-1])
        data.append([color,triangles])
    return data
def models():
    data={}
    for mode in ['sma','lemo']:
        fit=loadstep(here/'fit'/('fit-'+mode+'.step'))
        cols=['b7c3cc']+(['ddad53']*4 if mode=='sma' else ['bfc7cf'])+['373d44']*17+['8797a5']*4+['20465c','30657c','1e896e']
        assert len(cols)==len(fit)
        data['C'+mode]=mesh(zip(cols,fit))
        old=loadstep(here.parents[1]/'rev-b/cad'/('fit-'+mode+'.step'))
        colors=['b6c3cd','d7a347','ed813a','ad9852','dba451' if mode=='sma' else 'adbcc5','8597a3','d3ae6f','343b4d']+(['b69955'] if mode=='sma' else [])+['303449']*17+['778692']*4+['18394b','27536a','198272']
        assert len(old)==len(colors)
        data['B'+mode]=mesh(zip(colors,old))
    return data
if __name__=='__main__':
    data=models()
    packed=base64.b64encode(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)).decode()
    if (here/'template.html').exists():
        (here/'viewer.html').write_text((here/'template.html').read_text(encoding='utf8').replace('MODEL_DATA',packed),encoding='utf8')
    if '--concept' in __import__('sys').argv:
        for m in ('sma','lemo'): data['C'+m]=mesh(build(m))
        from render import render
        render(data)

