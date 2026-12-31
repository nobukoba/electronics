from pathlib import Path
import cadquery as cq
import struct, json,math
BASE=Path(__file__).resolve().parent
# Run this source next to the STEP part files in the GitHub project.
source=BASE if (BASE/'01_main_frame.step').exists() else BASE.parents[1]/'nim_upload'
parts=[cq.importers.importStep(str(source/(f+'.step'))).val() for f in ['01_main_frame','02_side_cover','03_front_panel','04_rear_panel']]
offsets=[(0,0,0),(125,0,0),(0,-50,0),(0,50,0)]
for name,shapes in [('NIM_1W_R0_assembled',parts),('NIM_1W_R0_exploded',[p.translate(cq.Vector(*o)) for p,o in zip(parts,offsets)])]:
    compound=cq.Compound.makeCompound(shapes)
    assert compound.isValid() and len(compound.Solids())==4
    path=BASE/(name+'.stl')
    # Binary STL; 0.25 mm linear deflection and 0.30 rad angular deflection, display mesh only.
    assert compound.exportStl(str(path),tolerance=.25,angularTolerance=.30,ascii=False)
    data=path.read_bytes()
    count=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*count and 0<count and len(data)<10_000_000
    bounds=compound.BoundingBox()
    print(name, 'triangles',count, 'size',len(data),'dimensions', (round(bounds.xlen,3),round(bounds.ylen,3),round(bounds.zlen,3)))
