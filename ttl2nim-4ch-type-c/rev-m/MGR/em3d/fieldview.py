"""Run with HDF5 + NumPy. Bundle 3D relative field magnitudes for offline viewing."""
from pathlib import Path
import numpy as np,h5py,json,base64
bundle={}
for kind in 'EH':
 with h5py.File('mapped/full5/'+kind+'.h5') as f:
  axes=[np.round(f['Mesh/'+k][:].astype(float)*1e3,5).tolist() for k in 'xyz']
  for j,freq in enumerate([1e9,3.44e9]):
   q=f['FieldData/FD/f'+str(j)]
   assert abs(q.attrs['frequency']-freq)<1e5
   v=np.linalg.norm(q[:],axis=0)
   assert list(v.shape)==list(map(len,axes)) and v.max()>0 and np.isfinite(v).all()
   db=20*np.log10(v/v.max()+1e-15)
   raw=np.round(255*np.clip(1+db/100,0,1)).astype('uint8')
   bundle[kind+str(j)]=[axes,base64.b64encode(raw.tobytes()).decode()]
   if kind=='H':
    z=np.argmin(abs(np.array(axes[2])-3.5))
    np.savez_compressed('map'+str(j)+'.npz',x=axes[0],y=axes[1],z=axes[2][z],db=db[:,:,z])
Path('fields.html').write_text(Path('fields.template').read_text(encoding='utf-8-sig').replace('NUMERIC_DATA',json.dumps(bundle)),encoding='utf8')
