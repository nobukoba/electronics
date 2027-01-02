"""Measure horizontal and front planes of both manufacturing meshes. Dimensions in mm."""
import numpy as np, shapely as sh
from pathlib import Path
from itertools import combinations
root=Path(__file__).parent
def load(name):
 return np.fromfile(root/f'SG32-R8-{name}.stl',offset=84,dtype=[('n','3f'),('v','(3,3)f'),('attr','u2')])['v'].astype(float)
lid,base=map(load,['lid','base'])
def plane(mesh,axis,h):
 triangles=mesh[np.all(abs(mesh[:,:,axis]-h)<1.e-5,axis=1)]
 return sh.union_all(sh.polygons(np.delete(triangles,axis,axis=2)))
def gap(parts):
 return min(a.distance(b) for a,b in combinations(parts,2))
log=[]
for name,axis,h,outer,inner,region,count in [('RCNP',2,29,30,27.6,sh.union_all([sh.box(19.3,10,60.7,24.9),sh.box(25,25,55,54)]),5),('OUTPUT',1,1,0,2,sh.box(16,19,64,27),6)]:
 floor=plane(lid,axis,h).intersection(region)
 face=plane(lid,axis,outer).intersection(region)
 back=plane(lid,axis,inner)
 assert region.difference(face).symmetric_difference(floor).area<.001
 assert floor.difference(back).area<.001
 parts=list(sh.get_parts(floor))
 assert len(parts)==count and gap(parts)>=1
 log.append(f'{name}: depth {abs(h-outer):.2f}, wall {abs(h-inner):.2f}, separation {gap(parts):.3f}')
 for p in sorted(parts,key=lambda g:g.bounds[0]):
  core=p.buffer(-.50,quad_segs=32)
  assert core.geom_type=='Polygon' and not core.is_empty and len(core.interiors)==len(p.interiors)
  recovered=core.buffer(.50,quad_segs=32)
  error=p.hausdorff_distance(recovered)
  assert error<.02 and p.difference(recovered.buffer(.02)).area<1e-6
  islands=[2*sh.maximum_inscribed_circle(sh.Polygon(r),tolerance=.001).length for r in p.interiors]
  assert min(islands,default=2)>1
  log.append(f'  X {p.bounds[0]:.2f}: rolling D1.00 max contour error {error:.4f}, island inscribed diameters {[round(x,3) for x in islands]}')
for name,m,z,z2,n,w,l in [('lid',lid,30,27.6,22,3.6,13.3),('base',base,0,2.4,12,3.2,18)]:
 surface=plane(m,2,z)
 holes=[sh.Polygon(r) for r in max(sh.get_parts(surface),key=lambda g:g.area).interiors]
 vents=[p for p in holes if abs(p.bounds[3]-p.bounds[1]-l)<.02]
 assert len(vents)==n and gap(vents)>1.6
 assert all(abs(p.bounds[2]-p.bounds[0]-w)<.02 for p in vents)
 assert sh.union_all(vents).intersection(plane(m,2,z2)).area<.001
 seats=[p for p in holes if p not in vents and p.area<25]
 assert len(seats)==4
 clearance=min(a.distance(b) for a in seats for b in vents)
 assert clearance>1.5
 log.append(f'{name}: slot to fastener edge {clearance:.3f}')
 area=sum(p.area for p in vents)
 log.append(f'{name}: {n} through slots {w} x {l}, web {gap(vents):.3f}, open area {area:.2f} mm2 ({area/52:.2f} percent)')
print(*log,sep='\n')
(root/'audit.txt').write_text('\n'.join(log)+'\n')
