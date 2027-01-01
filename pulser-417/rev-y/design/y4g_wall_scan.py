"""Sample material chord lengths across both distributed STL meshes. NumPy only."""
import sys,csv,io,itertools
from pathlib import Path
from zipfile import ZipFile
import numpy as np
src=Path(__file__).resolve().parents[1]/'timing/Y4/gnd/bottom-only/case/slim'
step=.05
def scan(t,d):
    # Rasterize triangles along an orthonormal basis; pair material entries and exits.
    d=d/np.linalg.norm(d)
    a=np.cross(d,np.eye(3)[np.argmin(abs(d))])
    a/=np.linalg.norm(a)
    M=np.array([a,np.cross(d,a),d])
    P=t@M.T
    A=P[:,0];B=P[:,1]-A;C=P[:,2]-A
    N=np.cross(B,C)
    det=N[:,2].copy()
    N/=np.linalg.norm(N,axis=1)[:,None]
    U=np.array([.318729,.172563])
    lo=np.ceil(P.min(1)[:,:2]/step-U).astype(int)
    hi=np.floor(P.max(1)[:,:2]/step-U).astype(int)
    hits=[]
    for i in np.where((abs(det)>1e-10)&(hi>=lo).all(1))[0]:
        (x,y),(u,v)=lo[i],hi[i]
        X=(np.arange(x,u+1)+U[0])*step-A[i,0]
        Y=(np.arange(y,v+1)[:,None]+U[1])*step-A[i,1]
        b=(X*C[i,1]-Y*C[i,0])/det[i]
        c=(Y*B[i,0]-X*B[i,1])/det[i]
        r,s=np.nonzero((b>=0)&(c>=0)&(b+c<=1))
        if not r.size:continue
        z=A[i,2]+B[i,2]*b[r,s]+C[i,2]*c[r,s]
        hits.append(np.column_stack(((s+x)*4096+r+y+2048,z,np.full(r.size,i))))
    H=np.concatenate(hits)
    H=H[np.lexsort((H[:,1],H[:,0]))]
    assert np.array_equal(H[::2,0],H[1::2,0])
    l,r=H[::2],H[1::2]
    n,m=N[l[:,2].astype(int)],N[r[:,2].astype(int)]
    assert (n[:,2]<0).all() and (m[:,2]>0).all()
    # Exclude grazing edge cuts. For near-parallel faces use mean normal projection.
    ok=((n*m).sum(1)<-.90)&(n[:,2]<-.65)&(m[:,2]>.65)
    h=(r[:,1]-l[:,1])*(m[:,2]-n[:,2])/2
    k=np.where(ok)[0]
    i=k[h[k].argmin()]
    xy=(np.stack((l[:,0]//4096,l[:,0]%4096-2048),1)+U)*step
    pos=np.column_stack((xy,(l[:,1]+r[:,1])/2))@M
    return [len(l),len(k),int((h[k]<.8-1e-4).sum()),*np.round([h[i],*pos[i]],5)]
def run(archive):
    rows=[]
    for name in ('base','lid'):
        data=archive.read(name+'-sma.stl')
        t=np.frombuffer(data,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')],offset=84)['v'].astype(float)
        for d in itertools.product([0,1,-1],repeat=3):
            if d<= (0,0,0):continue
            rows.append([name,*d,*scan(t,np.array(d))])
    return rows
if __name__=='__main__':
    with ZipFile(sys.argv[1] if len(sys.argv)>1 else src/'Y4G-SMA-slim-STL.zip') as z:
        rows=run(z)
    with Path(sys.argv[2] if len(sys.argv)>2 else 'walls.csv').open('w',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow('part,dx,dy,dz,chords,opposed,below_0.8,min_screen_mm,x,y,z'.split(','))
        writer.writerows(rows)
    for name in ('base','lid'):
        q=[row for row in rows if row[0]==name]
        print(name,np.sum([row[4:7] for row in q],axis=0),min(q,key=lambda row:row[7]))
