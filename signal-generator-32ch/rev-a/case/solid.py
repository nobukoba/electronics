"""Q13 PA12 enclosure, mm. USB/DC at Y=77. Z=0 is underside."""
from pathlib import Path
from manifold3d import Manifold as M
import trimesh as tm
import numpy as np
out=Path(__file__).resolve().parent
def box(x,y,z,w,d,h):
    return M.cube((w,d,h),True).translate((x,y,z))
def cyl(x,y,z,r,h):
    return M.cylinder(h,r,quality=48).translate((x,y,z))
def shell(z,h,in_z):
    return box(47.5,38.5,z,95,77,h)-box(47.5,38.5,in_z,91,73,h)
base=shell(3,6,5.4)
lid=shell(18,24,15.6)
for x in (6.5,88.5):
    for y in (6.5,70.5):
        bore=cyl(x,y,-1,1.25,32)
        base=(base+cyl(x,y,2,2.65,4.9))-bore
        lid=(lid+cyl(x,y,8.7,2.65,19.4))-bore
# U slots permit vertical assembly. Clear USB overmould and KEL ejectors.
for x,y,w,h in [(15,76,11,20.7),(32,76,16,15),(47.5,1,70,21.5)]:
    lid-=box(x,y,h/2,w,6,h)
def slot(x,y,z,w,d,h):
    return box(x,y,z,w-d,d,h)+cyl(x-(w-d)/2,y,z-h/2,d/2,h)+cyl(x+(w-d)/2,y,z-h/2,d/2,h)
for i in range(8):
    for dy in [-3.85,3.85]:
        lid-=slot(0,0,29,6,3.2,6).rotate((0,0,90)).translate((47.5+(i-3.5)*4.7,41.5+dy,0))
for x,w in [(26,8.2),(47.5,13),(69,8.2)]:
    base-=slot(x,18,1,w,2,5)
assert (base^lid).volume()<1e-6
for b in [box(47.5,38.5,7.7,90,72,1.6),box(15,70.3,14,9,14.4,11),
          box(32,74.5,10.25,10,9,3.5),box(47.5,5.1,12,58.31,17.4,7)]:
    assert (b^lid).volume()<1e-6 and (b^base).volume()<1e-6
# Conservative clearance gauge, not kinematics. At full insertion it extends
# 9.2 mm behind the mating face. Width includes 4.845 mm per ejector.
for y in (-16,-12,-8,-5.2):
    gauge=box(47.5,y,12,68,21.6,10)
    assert (gauge^lid).volume()<1e-6 and (gauge^base).volume()<1e-6
assert (95-70)/2-(6.5+2.65)>3 and 27.6-21.5>6
for name,solid in [('base',base),('lid',lid.translate((0,0,-6)))]:
    m=solid.to_mesh()
    mesh=tm.Trimesh(m.vert_properties[:,:3],m.tri_verts)
    path=out/('SG32-Q13-'+name+'.stl')
    mesh.export(path)
    obj=tm.load_mesh(path)
    assert obj.is_volume and obj.body_count==1 and obj.is_watertight
    print(name,obj.extents,round(obj.volume/1000,2),'cm3',len(obj.faces),'triangles')
