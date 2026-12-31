"""Transform uncompressed MG57 case meshes from the assembly datum to board coordinates."""
from pathlib import Path
import sys,zipfile,numpy as np,hashlib
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root.parents[1]/'case/MG57/TTL2NIM-MG57-JLC3DP.zip'
with zipfile.ZipFile(src) as z:
 for half in ['base','lid']:
    data=z.read('TTL2NIM-MG57-'+half+'.stl')
    tri=np.frombuffer(data,dtype='3f,(3,3)f,u2',offset=84).copy()
    tri['f0'][:,1]*=-1
    pts=tri['f1'];pts[:,:,1]=47.5-pts[:,:,1];pts[:,:,2]-=7.1
    pts[:,[1,2]]=pts[:,[2,1]]
    out=data[:84]+tri.tobytes()
    path=root/(half+'.stl')
    if path.exists():assert path.read_bytes()==out
    else:path.write_bytes(out)
    print(half,hashlib.sha256(out).hexdigest())
