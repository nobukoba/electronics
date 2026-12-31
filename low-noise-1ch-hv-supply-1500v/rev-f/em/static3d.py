"""3-D node-based finite volume, linear dielectric, PEC. Units mm, pF."""
from geometry import *
import numpy as np, scipy.sparse as sp, pyamg,sys,csv
h,g,pad=map(int,sys.argv[1:4])
parts=model(g)
tag=f'c{h}-{g}-{pad}'
if 'pads' in sys.argv:
    assert h==1
    tag+='-tp'
    for row in csv.DictReader((root.parent/'bench/points.csv').read_text(encoding='utf8').splitlines()):
        x,y=int(row['x_mm']),int(row['y_mm'])
        # Pad envelope 2x2 mm, low impedance except the monitor tap.
        parts.append(('mon' if row['net']=='MON_OUT' else 'return',(x-1,y-1,12),(x+1,y+1,12)))
# uniform 2 mm or geometry-aligned coarser mesh
axes=[np.unique(list(range(-pad,L+pad+1,h))+[v[i] for n,a,b in parts for v in (a,b)]) for i,L in enumerate([160,120,56])]
if h==1:
    # 1 mm over board and signal leads, 2 mm in surrounding air
    axes=[np.unique(np.r_[x[::2],np.arange(lo,hi+1)]) for x,(lo,hi) in zip(axes,[(8,152),(0,116),(6,32)])]
size=tuple(map(len,axes)); idx=np.arange(np.prod(size),dtype=np.int32).reshape(size)
labels=np.full(size,'',dtype='<U8')
for i in range(3):
    for j in (0,-1):np.moveaxis(labels,i,0)[j]='outside'
def span(a,b,add):return tuple(slice(np.searchsorted(x,l),np.searchsorted(x,u)+add) for x,l,u in zip(axes,a,b))
for n,a,b in parts:
    mask=span(a,b,1)
    assert np.all((labels[mask]=='')|(labels[mask]==n))
    labels[mask]=n
eps=np.ones(tuple(np.array(size)-1))
for n,e,a,b in media():eps[span(a,b,0)]=e
# Edge conductance = sum of adjacent cell epsilon * transverse quarter area / length
ds=[np.diff(x).astype(float) for x in axes]
vol=eps*np.einsum('i,j,k->ijk',*ds)
ii=[];jj=[];gg=[]
for d in range(3):
    left=np.moveaxis(idx,d,0)[:-1];right=np.moveaxis(idx,d,0)[1:]
    q=np.moveaxis(vol,d,0)/ds[d][:,None,None]**2/4
    v=np.zeros(left.shape)
    for j in (0,1):
        for k in (0,1):v[:,j:j+q.shape[1],k:k+q.shape[2]]+=q
    ii.append(left.ravel());jj.append(right.ravel());gg.append(v.ravel())
A=sp.csr_matrix((np.concatenate(gg),(np.concatenate(ii),np.concatenate(jj))),shape=(idx.size,idx.size))
A=A+A.T
A=sp.diags(np.asarray(A.sum(1)).ravel())-A
free=np.where(labels.ravel()=='')[0]
B=A[free,:][:,free].tocsr()
ml=pyamg.ruge_stuben_solver(B,max_coarse=64)
def solve(values):
    u=np.zeros(size)
    for key,val in values.items():u[labels==key]=val
    b=-(A@u.ravel())[free]
    sol=ml.solve(b,tol=1e-10,accel='cg',maxiter=150)
    residual=np.linalg.norm(B@sol-b)/np.linalg.norm(b)
    assert residual<1e-8
    u.ravel()[free]=sol
    return u,residual
with (root/(tag+'.csv')).open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['target','other','mutual_fF','relative_residual'])
    for n in ['hv','fb','ov','mon','acin']:
        u,res=solve({n:1})
        charge=(A@u.ravel()).reshape(size)*8.8541878128
        for k in sorted(set(x[0] for x in parts)-{n}):
            c=-charge[labels==k].sum()
            w.writerow([n,k,round(c,7),f'{res:.3g}'])
            if k=='acin':print(tag,n,c,flush=True)
u,res=solve(dict(drv=0,acin=0,bus=15,a=254,b=507,c=761,d=1014,e=1268,raw=1520.8,mid=1510.4,hv=1500,fb=1.5,ov=1500/1010,mon=1.5))
E=np.sqrt(sum(t*t for t in np.gradient(u,*axes)))
E[labels!='']=0
peak=np.unravel_index(np.argmax(E),size)
loc=[int(ax[i]) for ax,i in zip(axes,peak)]
np.savez_compressed(cache/(tag+'.npz'),x=axes[0],y=axes[1],z=axes[2],u=u,E=E)
(root/(tag+'.txt')).write_text(f'nodes {size}   DC residual {res:.3g}   peak sample {E[peak]:.4f} V/mm at {loc} mm\n',encoding='ascii')
