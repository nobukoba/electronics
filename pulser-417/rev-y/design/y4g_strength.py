"""Local static screening on the plain SMA STEP. N, mm, MPa."""
import sys, csv, gmsh
from scipy.sparse import diags
import numpy as np
from pathlib import Path
from skfem import MeshTet, Basis, ElementVector, ElementTetP1, asm, condense
from skfem.models.elasticity import linear_elasticity, lame_parameters
from scipy.sparse.linalg import cg
E,nu=3200.,.35
la,mu=lame_parameters(E,nu)
def test(case,h):
    isbase=case=='nut'
    lip=case=='lip'
    x,y=(0.,14.7) if lip else (30.35 if case=='right' else 4.,4.)
    gmsh.clear()
    o=gmsh.model.occ
    solid=o.importShapes(str(src/('base-sma.step' if isbase else 'lid-sma.step')))
    box=o.addBox(-.1,11.1,9,1.4,7.2,3) if lip else o.addBox(x-3.5,y-3.5,-.1,7,7,13)
    o.intersect(solid,[(3,box)])
    o.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',h)
    gmsh.option.setNumber('Mesh.MeshSizeMin',h*.65)
    gmsh.model.mesh.generate(3)
    ids,xyz,_=gmsh.model.mesh.getNodes()
    _,cells=gmsh.model.mesh.getElementsByType(4)
    ix=np.zeros(ids.max()+1,dtype=int)
    ix[ids]=np.arange(len(ids))
    m=MeshTet(xyz.reshape(-1,3).T.copy(),ix[cells].reshape(-1,4).T.copy()).remove_unused_nodes()
    b=Basis(m,ElementVector(ElementTetP1()))
    K=asm(linear_elasticity(la,mu),b)
    p=m.p.T
    z=p[:,2]
    fixed=np.isclose(z,11.85 if lip else 3.5 if isbase else 5.1)
    D=b.nodal_dofs[:,fixed].ravel()
    faces=m.facets[:,m.boundary_facets()].T
    tri=p[faces]
    r=np.linalg.norm(tri[:,:,:2]-[x,y],axis=2)
    Z=tri[:,:,2]
    if lip:
        on=np.all(np.isclose(tri[:,:,0],0) & (Z<=10.55+1e-6),axis=1)
    elif isbase:
        cen=tri.mean(axis=1)[:,:2]-[x,y]
        on=np.all(np.isclose(Z,2.65),axis=1)&(np.max(abs(cen@np.array([[1,.5,-.5],[0,.8660254,.8660254]])),axis=1)<=2)
    else:
        on=np.all(np.abs(Z-r-9.35)<1e-5,axis=1)&(r.mean(axis=1)<2.)
    t=tri[on]
    norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])/2
    ax=0 if lip else 2
    norm*=np.sign(norm[:,ax,None])*(1 if lip or isbase else -1)
    area=abs(norm[:,ax].sum())
    assert 4<area<12,area
    F=np.zeros_like(p)
    load=2 if lip else 10
    for i in range(3): np.add.at(F,faces[on,i],norm*load/(3*area))
    A,f,U,I=condense(K,F.ravel(),D=D)
    U[I],err=cg(A,f,M=diags(1/A.diagonal()),rtol=1e-8,maxiter=4000)
    assert err==0 and np.isfinite(U).all()
    g=b.interpolate(U).grad[:,:,:,0].transpose(2,0,1)
    S=mu*(g+g.transpose(0,2,1))+la*np.trace(g,axis1=1,axis2=2)[:,None,None]*np.eye(3)
    peak=np.linalg.eigvalsh(S)[:,2]
    return [case,h,load,len(peak),area,np.linalg.norm(U.reshape(-1,3),axis=1).max(),np.percentile(peak,99),peak.max()]
# Separate sensitivity sweep. Offsets are hypotheses, not supplier specifications.
from itertools import product
src=Path(sys.argv[1])
with Path(sys.argv[2]).with_name('fit-sensitivity.csv').open('w',newline='') as report:
    tab=csv.writer(report,lineterminator='\n')
    tab.writerow('case d_length d_PCB d_lid_stack d_nut_stack overlap_mm'.split())
    for name,deltas in [('nominal',[(0,)*4]),('controlled',product(*[(-v,v) for v in (.1,.05,.1,.1)])),('stress',product(*[(-v,v) for v in (.2,.16,.2,.2)]))]:
        for dl,db,dh,dn in deltas:
            overlap=10+dl-(6.45+dh+1.60+db+.85+dn)
            tab.writerow([name,dl,db,dh,dn,round(min(overlap,1.6),4)])
gmsh.initialize([])
gmsh.option.setNumber('General.Terminal',0)
with Path(sys.argv[2]).open('w',newline='') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('part mesh_mm load_N tets projected_mm2 max_disp_mm p99_tensile_MPa max_tensile_MPa'.split())
    for h in (.45,.30,.23):
        for case in ('left','right','nut','lip'):
            row=test(case,h)
            print(row,flush=True)
            w.writerow(row)
gmsh.finalize()
