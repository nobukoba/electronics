from pathlib import Path
import os,importlib.util
if os.name=='nt':
    paths=[Path(importlib.util.find_spec(pkg).origin).parent for pkg in ['mitsuba','drjit']]+[Path('C:/Program Files/KiCad/10.0/bin')]
    dlls=[os.add_dll_directory(str(q.resolve())) for q in paths if q.exists()]
import mitsuba as mi
mi.set_variant('scalar_rgb')
from build import *
import numpy as np
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
T=mi.ScalarTransform4f
parts=make('sma')
parts.pop('cell-holder')
cx=x0+placed['BT1'][2]
parts.update(cell=pin(cx,14.85,zt,10,3),cap=pin(cx,14.85,zt+3,9.65,.2),clip=box(cx-3,3.25,8.32,6,23,.25),
             contact=pin(-7.88,14.7,5.58,2.29,1.5,(1,0,0)),socket=pin(-7.91,14.7,5.58,.55,.1,(1,0,0)))
for i,y in enumerate([3.25,26]):
    parts['leg'+str(i)]=box(cx-3,y,zt,6,.25,3.25)
def rgb(c):return dict(type='rgb',value=c)
def mat(c,m=0.,r=.36):return dict(type='principled',base_color=rgb(c),metallic=float(m),roughness=r)
metal=mat([.58,.65,.72],.88,.29)
colors=dict(lid=mat([.026,.27,.33]),base=mat([.022,.046,.072]),board=mat([.012,.22,.096]),sma=mat([.94,.51,.084],.84,.28),contact=mat([.87]*3),socket=mat([.04]*3),clip=mat([.42,.46,.49],.76),SW1=mat([.065]*3))
d=dict(type='scene',integrator=dict(type='path',max_depth=4,hide_emitters=True),sky=dict(type='constant',radiance=rgb([.57]*3)),
       floor=dict(type='rectangle',to_world=T().scale([400]*3),bsdf=mat([.75,.8,.85])),
       key=dict(type='rectangle',to_world=T().look_at(origin=[62,-18,82],target=[14,14,0],up=[0,1,0])@T().scale([39]*3),emitter=dict(type='area',radiance=rgb([4]*3))))
for k,obj in parts.items():
    f=dest/(k+'.ply')
    BRepMesh_IncrementalMesh(obj,.015,False,.13,True)
    sw=StlAPI_Writer()
    sw.ASCIIMode=False
    assert sw.Write(obj,str(dest/'mesh.stl'))
    a=np.fromfile(dest/'mesh.stl',dtype=[('n','<3f4'),('v','<f4',(3,3)),('attr','<u2')],offset=84)['v']
    n=len(a)
    faces=np.empty(n,dtype=[('count','u1'),('ids','<i4',(3,))])
    faces['count']=3
    faces['ids']=np.arange(n*3).reshape(n,3)
    with f.open('wb') as out:
        out.write(f'''ply
format binary_little_endian 1.0
element vertex {3*n}
property float x
property float y
property float z
element face {n}
property list uchar int vertex_indices
end_header
'''.encode())
        a.tofile(out)
        faces.tofile(out)
    d[k]=dict(type='ply',filename=str(f),face_normals=True,bsdf=colors.get(k,metal))
for view,z,w in [('closed',6,54),('open',21,64)]:
    d['sensor']=dict(type='orthographic',to_world=T().look_at(origin=[-48,-72,z+69],target=[15,14,z],up=[0,0,1])@T().scale([w/2]*3),film=dict(type='hdrfilm',width=940,height=930,filter=dict(type='gaussian')))
    for k in parts:
        dz=0 if k=='base' or k.startswith('nut') else 34 if k.startswith('head') else 25 if k=='lid' else 11
        d[k]['to_world']=T().translate([0,0,dz if view=='open' else 0])
    scene=mi.load_dict(d)
    mi.util.write_bitmap(str(dest/(view+'.png')),mi.render(scene,spp=int(os.environ.get('SPP','36'))))
