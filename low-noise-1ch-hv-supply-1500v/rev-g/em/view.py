"""Export six z slices from actual solver dumps, not a radiation estimate."""
from geometry import *
import numpy as np,h5py,base64,json
planes=[10,12,16,20,28,36]
out={};Z={}
for mode in ['DC','E100','H100','E500','H500']:
    both=[]
    for g in (0,1):
        if mode=='DC':
            f=np.load(cache/f'c1-{g}-24.npz')
            def at(d,req):
                return abs(f[d][:,None]-np.asarray(req)[None,:]).argmin(axis=0)
            arr=f['E'][np.ix_(at('x',range(0,161,2)),at('y',range(0,121,2)),at('z',planes))]
            Z[mode]=planes
        else:
            with h5py.File(cache/f'p2-{g}-0-24'/(mode[0]+'.h5')) as f:
                v=f['FieldData/FD/'+('f0' if '100' in mode else 'f1')][:]
                coord=[np.round(f['Mesh/'+d][:]*1000,3) for d in 'xyz']
                # Bring staggered cell data to the common plotting coordinates
                from scipy.interpolate import RegularGridInterpolator
                xyz=np.stack(np.meshgrid(range(0,161,2),range(0,121,2),planes,indexing='ij'),axis=-1)
                arr=RegularGridInterpolator(coord,np.linalg.norm(v,axis=0))(xyz)
                Z[mode]=planes
        both.append(arr)
    arr=np.stack(both)
    if mode=='DC':q=arr/600
    else:q=1+20*np.log10(np.maximum(arr/arr.max(),1e-6))/90
    packed=np.rint(255*np.clip(q,0,1)).astype('uint8').transpose(0,3,2,1)
    assert packed.shape==(2,6,61,81)
    out[mode]=base64.b64encode(packed.tobytes()).decode()
template=(root/'page.template').read_text(encoding='utf8')
(root/'fields.html').write_text(template.replace('VALUES',json.dumps(out)).replace('HEIGHTS',json.dumps(planes)),encoding='utf8')
