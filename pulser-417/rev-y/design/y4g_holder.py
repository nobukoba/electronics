"""Optional local KiCad 10.0 3034 STEP cross-check; no library model in repo."""
import csv, os, sys, math
from pathlib import Path
folder=Path(os.environ['Y3_WORK'])/'plain/compact'
sys.path.insert(0,str(folder.resolve()))
from build import (STEPControl_Reader, IFSelect_RetDone, gp_Trsf, gp_Ax1, gp_Pnt,
    gp_Dir, gp_Vec, BRepBuilderAPI_Transform, BRepAlgoAPI_Common, volume,
    x0, W, y0, zt, holes, placed, dest, pin)
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
lib=Path(os.environ.get('KICAD10_3DMODEL_DIR','C:/Program Files/KiCad/10.0/share/kicad/3dmodels'))
def read(path):
    r=STEPControl_Reader()
    assert r.ReadFile(str(path))==IFSelect_RetDone
    r.TransferRoots()
    return r.OneShape()
clip=read(lib/'Battery.3dshapes/BatteryHolder_Keystone_3034_1x20mm.step')
lid=read(dest/'lid-sma.step')
rows=[]
# Mounting pads on Y axis. Test both possible rotations, no solder standoff.
for angle in (-90,90):
    t=gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),math.radians(angle))
    t.SetTranslationPart(gp_Vec(x0+placed['BT1'][2],W-y0-placed['BT1'][3],zt))
    sh=BRepBuilderAPI_Transform(clip,t,True).Shape()
    targets={'lid':lid}
    for k,(x,y) in enumerate(holes):
        targets[f'head_envelope_{k}']=pin(x,y,9.62,2,1.20)
    for k,obj in targets.items():
        op=BRepAlgoAPI_Common(sh,obj)
        assert op.IsDone() and abs(volume(op.Shape()))<1e-6
        gap=BRepExtrema_DistShapeShape(sh,obj)
        assert gap.IsDone() and gap.Value()>0
        rows.append((angle,k,round(gap.Value(),5)))
with (folder/'holder.csv').open('w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow(['rotation_deg','other','gap_mm'])
    w.writerows(rows)
print(rows)
