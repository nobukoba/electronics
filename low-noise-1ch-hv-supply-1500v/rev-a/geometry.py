from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.IFSelect import IFSelect_RetDone
class Body:
    def __init__(self,s): self.s=s
    def cut(self,b): return Body(BRepAlgoAPI_Cut(self.s,b.s).Shape())
    def overlaps(self,b):
        test=BRepAlgoAPI_Common(self.s,b.s)
        assert test.IsDone()
        return TopExp_Explorer(test.Shape(),TopAbs_SOLID).More()
def block(x,y,z,w,d,h):
    return Body(BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape())
def shaft(x,y,z,r,d):
    return Body(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,1,0)),r,d).Shape())
def export(parts,out):
    writer=STEPControl_Writer()
    for b in parts.values():
        assert writer.Transfer(b.s,STEPControl_AsIs)==IFSelect_RetDone
    assert writer.Write(str(out/'fit-only.step'))==IFSelect_RetDone
    for k in ['tray','lid','guard']:
        s=parts[k].s
        BRepMesh_IncrementalMesh(s,0.03,False,0.15,True)
        assert StlAPI_Writer().Write(s,str(out/(k+'-fit.stl')))
