"""Maxwell matrix on the Rev Y board. Coordinates and lengths in mm."""
from cap import copper,base,np,csv
from concurrent.futures import ProcessPoolExecutor
labels=dict(PIN=2,DRV=3,AC=4,MID=5,MATCH=6,BASE=7,LOGIC=8)
def extract(spec):
    h,span,um,mask_er,lam=spec
    n=2*round(span/2/h)+1
    def read(ext):return copper(ext,h,n,labels,(13,12))
    bot,top=read('gbl'),read('gtl')
    assert top.max()<=1
    assert all((bot==k).sum()>20 for k in labels.values())
    assert max(bot[0].max(),bot[-1].max(),bot[:,0].max(),bot[:,-1].max())<=1
    # 35um Cu; compare air against a conformal coating with Gerber windows.
    air=np.array([.035,.035+um/1000,.10,.21,.4,.72,1.2,2,3.4])
    z=np.r_[-air[::-1],0,.07,.17,.32,.52,.765,1.01,1.21,1.36,1.46,1.53,1.53+air]
    dz=np.diff(z)
    e=np.where((z[:-1]>=0)&(z[1:]<=1.53),4.3,1.)[:,None,None]
    e=np.broadcast_to(e,(len(dz),n,n)).copy()
    metal=np.zeros((len(z),n,n),np.uint8)
    for i,step,cu,mask in [(9,-1,bot,read('gbs')),(-10,1,top,read('gts'))]:
        metal[i]=metal[i+step]=cu
        # Over copper: mask on the outer face. Away from copper: coat dielectric.
        a=min(i,i+step)
        e[a][(mask==0)&(cu==0)]=1+(mask_er-1)*lam/35
        e[a+step][(mask==0)&(cu>0)]=mask_er
    metal[:,[0,-1]]=1;metal[:,:,[0,-1]]=1
    mat=charges(metal,e,h,dz,list(labels.values()))
    m=np.array(mat)
    err=np.abs(m-m.T).max()
    assert err<1e-5 and (m.sum(1)>0).all() and (m-np.diag(m.diagonal())).max()<1e-6
    return [[*spec,err,name,*row] for name,row in zip(labels,(m+m.T)/2)]
def charges(metal,e,h,dz,nets):
    # Discrete conductor charges in pF for 1 V excitation.
    dz=dz[:,None,None]
    vert=e*h*h/dz
    g=np.pad(e*dz/2,((1,1),(0,0),(0,0)))
    g=g[:-1]+g[1:]
    gx=(g[:,:,1:]+g[:,:,:-1])/2
    gy=(g[:,1:]+g[:,:-1])/2
    edges=[(np.s_[:-1],np.s_[1:],vert),(np.s_[:,:-1],np.s_[:,1:],gy),(np.s_[:,:,:-1],np.s_[:,:,1:],gx)]
    diag=np.zeros_like(g)
    for lo,hi,w in edges:diag[lo]+=w;diag[hi]+=w
    inv=(metal==0)/diag
    def op(u):
        v=diag*u
        for lo,hi,w in edges:
            v[lo]-=w*u[hi];v[hi]-=w*u[lo]
        return v
    mat=[]
    for k in nets:
        v=(metal==k).astype(float)
        r=-op(v);p=r*inv;rr=(r*p).sum()
        for it in range(2000):
            q=op(p);alpha=rr/(p*q).sum()
            v+=alpha*p;r-=alpha*q
            w=r*inv;rn=(w*r).sum()
            if rn<1e-11:break
            p=w+rn/rr*p;rr=rn
        else:raise RuntimeError('convergence')
        charge=op(v)*.0088541878128
        mat.append([charge[metal==j].sum() for j in nets])
    return mat

if __name__=='__main__':
    cases=[(.125,16,12.7,3.8,20.32),(.10,16,12.7,3.8,20.32)]
    with ProcessPoolExecutor(3) as pool,(base/'jlc-matrix.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['grid_mm','span_mm','mask_um','mask_er','laminate_um','symmetry_error_pF','net',*labels])
        for rows in pool.map(extract,cases):w.writerows(rows);f.flush()
