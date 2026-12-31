"""Sample the two watertight M54F STL solids at cell centres and merge occupied runs."""
import numpy as np
def blocks(root,mesh):
    nodes=list(mesh.values())
    X,Y,Z=[(a[1:]+a[:-1])/2 for a in nodes]
    cells=np.zeros((len(X),len(Y),len(Z)),bool)
    # Irrational sub-micron offsets avoid rays exactly through mesh vertices.
    for name in ['base','lid']:
        tri=np.fromfile(root/(name+'.stl'),dtype='3f,(3,3)f,u2',offset=84)['f1'].astype(float)
        a=tri[:,0];b=tri[:,1]-a;c=tri[:,2]-a
        det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
        lo=tri[:,:,1].min(1);hi=tri[:,:,1].max(1)
        for j,y in enumerate(Y+.00001731):
            mask=(lo<=y)&(hi>=y)&(abs(det)>1e-11)
            if not mask.any():continue
            u,v,w,D=a[mask],b[mask],c[mask],det[mask]
            dx=X[:,None]+.0000137-u[:,0];dy=y-u[:,1]
            t=(dx*w[:,1]-dy*w[:,0])/D
            s=(dy*v[:,0]-dx*v[:,1])/D
            ii,k=np.where((s>=0)&(t>=0)&(s+t<=1))
            z=u[k,2]+t[ii,k]*v[k,2]+s[ii,k]*w[k,2]
            assert not np.any(np.bincount(ii)%2),(name,j)
            hits=np.zeros((len(X),len(Z)+1),np.int32)
            np.add.at(hits,(ii,np.searchsorted(Z+.0000031,z)),1)
            cells[:,j]|=(np.cumsum(hits,axis=1)[:,:-1]%2).astype(bool)
    vol=np.einsum('ijk,i,j,k',cells,*[np.diff(n) for n in nodes])
    print('STL sampled volume',vol,'mm3')
    assert 8000<vol<30000
    count=0
    for i,j,k in zip(*np.where(cells)):
        if not cells[i,j,k]:continue
        x,y,z=i+1,j+1,k+1
        while x<len(X) and cells[x,j,k]:x+=1
        while y<len(Y) and cells[i:x,y,k].all():y+=1
        while z<len(Z) and cells[i:x,j:y,z].all():z+=1
        cells[i:x,j:y,k:z]=False
        count+=1
        yield [nodes[0][i],nodes[1][j],nodes[2][k]],[nodes[0][x],nodes[1][y],nodes[2][z]]
    print('shell blocks',count)
