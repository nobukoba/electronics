"""Y4G SLA screening. Run after y4g_slim.py with the same Y3_WORK and OCP."""
from pathlib import Path
import os,sys,math,csv
from itertools import product
folder=Path(os.environ["Y3_WORK"])/'plain/compact'
sys.path.insert(0,str(folder.resolve()))
from build import (dest,box,cut,volume,STEPControl_Reader,IFSelect_RetDone,
    BRepBuilderAPI_Transform,BRepAlgoAPI_Common,gp_Trsf,gp_Vec)
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as Gap
def read(name):
    r=STEPControl_Reader()
    assert r.ReadFile(str(dest/(name+'.step')))==IFSelect_RetDone
    r.TransferRoots()
    return r.OneShape()
base,lid,board=map(read,['base-sma','lid-sma','board-common'])
def offset(a,x,y,z):
    tr=gp_Trsf()
    tr.SetTranslation(gp_Vec(x,y,z))
    return BRepBuilderAPI_Transform(a,tr,True).Shape()
def common(a,b):
    op=BRepAlgoAPI_Common(a,b)
    assert op.IsDone()
    return abs(volume(op.Shape()))
rows=[]
def margin(label,value):
    rows.append((label,round(value,5),'contact' if abs(value)<1e-6 else 'clear' if value>0 else 'risk'))
for key,a,b in [('shell',base,lid),('SW1 body to base',box(9.6,2,2.65,6.8,2.8,1.4),base),
                ('PCB to skirt (supports excluded)',board,box(0,0,4.65,34.35,1.15,.9))]:
    dist=Gap(a,b)
    assert dist.IsDone()
    margin(key,dist.Value())
assert abs(rows[0][1]-.20)<.00001
# Translate shells only. Combined vertical stack: two seat heights and PCB thickness.
# Not a manufacturer position tolerance or a simulation of warpage.
cases=[]
for x,y,z in product([-.20,0,.20],[-.20,0,.20],[-.56,0,.56]):
    shifted=offset(lid,x,y,z)
    v=common(shifted,base)
    cases.append((x,y,z,round(v,7)))
# Model trimming only the lower edge of the upper shell in compressed cases.
# 0.38 is a stress test, not a fixed machining allowance.
trimmed=cut(lid,box(-1,-1,0,37,31,3.51))
rework=[]
for x,y,z,raw in cases:
    remove=.38 if raw>1e-6 and z<0 else 0.
    result=common(offset(trimmed,x,y,z),base) if remove else raw
    rework.append((x,y,z,remove,round(result,7)))
assert max(row[-1] for row in rework)<1e-6
for x,y,z in [(.40,0,0),(0,.40,0),(.30,.30,0),(0,0,-.60)]:
    cases.append((x,y,z,round(common(offset(lid,x,y,z),base),7)))
# Independent dimensional bounds, centered parts. Diametral errors are halved only
# for symmetric features. Treat cutouts at split planes separately.
margin('radial rim centered',.30-(.30+.20)/2)
margin('radial rim with additional 0.2 eccentricity',.30-(.30+.20)/2-.20)
margin('axial seam compressed',.20-.20-.20-.16)
margin('lip to PCB',.27-.20)
margin('overlap at max separation',.65-.20-.20-.16)
margin('holder roof with two height errors',.50-.20-.20)
margin('M2 shaft centered',(2.80-.30-2.00)/2)
margin('M2 shaft with 0.20 offset',(2.80-.30-2.00)/2-.20)
margin('nut AF fit, full width',4.31-.30-4.)
margin('nut rotation stop, full width',8/math.sqrt(3)-4.31-.30)
margin('nut recess',1.92-.20-1.60)
margin('engagement with seat depth errors and PCB only',1.10-.20-.20-.16)
margin('SMA centered with 1 deg rotation',(6.90-.30-6.5*(math.cos(math.pi/180)+math.sin(math.pi/180)))/2)
margin('SMA as above with 0.20 offset',rows[-1][1]-.20)
margin('SMA vertical edge adverse location and PCB thickness',.20-.20-.16)
margin('switch lower edge at small height',1.35-.20)
margin('pocket radial to boss (unrebated)',3.99-4.31/math.sqrt(3))
margin('pocket to rebate corner',math.hypot(4-4.31/math.sqrt(3)*math.cos(math.pi/12)-1.30,2.93-1.92))
for filename,header,data in [('trim.csv',['x_mm','y_mm','z_mm','trim_mm','intersection_mm3'],rework),('fit.csv',['condition','margin_mm','state'],rows),('shifts.csv',['x_mm','y_mm','z_mm','intersection_mm3'],cases)]:
    with (folder/filename).open('w',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(data)
print(rows[:3],len(cases),[x for x in cases if x[-1]>1e-6])
