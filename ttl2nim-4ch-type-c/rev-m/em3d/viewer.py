"""Bundle the physical grid, frequency-domain field magnitudes and port sweeps."""
import h5py,numpy as np,base64,json,csv
from pathlib import Path
root=Path(__file__).resolve().parent
data={}
for src in ('3','12'):
 for kind in 'EH':
  with h5py.File('full'+src+'/'+kind+'.h5') as a:
   axes=[np.round(a['Mesh/'+k][:]*1e3,5).tolist() for k in 'xyz']
   for i,f in enumerate([1e9,4e9]):
    ds=a['FieldData/FD/f'+str(i)]
    assert abs(ds.attrs['frequency']-f)<1e5
    v=np.linalg.norm(ds[:],axis=0)
    assert list(v.shape)==list(map(len,axes)) and v.max()>0
    if kind=='H' and src=='3':
     z=int(np.argmin(abs(np.array(axes[2])-3.5)))
     np.savez_compressed(root/('slice'+str(i)+'.npz'),x=axes[0],y=axes[1],v=20*np.log10(v[:,:,z]/v.max()+1e-15))
    raw=np.round(255*np.clip(1+20*np.log10(v/v.max()+1e-15)/100,0,1)).astype('uint8')
    data[src+kind+str(i)]=[axes,base64.b64encode(raw.tobytes()).decode()]
spectra={}
for mode in ['bare','full','fine']:
 for src in ['3','12']:
  name=mode+src
  a=np.loadtxt(root/(name+'.csv'),skiprows=1,delimiter=',').T
  spectra[name]=a[1:].round(3).tolist()
html=(root/'viewer.template').read_text(encoding='utf8')
(root/'viewer.html').write_text(html.replace('MATRIXVALUES',json.dumps(np.maximum(-200,20*np.log10(np.maximum(abs(np.load('network.npz')['windowed'].transpose(1,0,2)),1e-12))).round(3).tolist())).replace('FIELDVALUES',json.dumps(data)).replace('SWEEPS',json.dumps(spectra)),encoding='utf8')
