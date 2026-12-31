"""Run after render.py. Export inspection models, in metres, with named parts."""
from pathlib import Path
import numpy as np,struct,json
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
dst=root.parent/'timing/match/Y1M'
for opened in [False,True]:
    doc=dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[])
    data=bytearray()
    for p in sorted((root/'fit').glob('*.ply')):
        k=p.stem
        head,b=p.read_bytes().split(b'end_header\n')
        n=int(head.split(b'element vertex ')[1].split()[0])
        a=np.frombuffer(b,dtype='<f4',count=n*3).reshape(-1,3).copy()
        if opened:a[:,2]+=0 if k=='base' or k.startswith('nut') else 34 if k.startswith('head') else 25 if k=='lid' else 11
        a=a[:,[0,2,1]]*[.001,.001,-.001]
        normals=np.cross(a[1::3]-a[::3],a[2::3]-a[::3])
        length=np.linalg.norm(normals,axis=1)
        ok=length>1e-18
        a=a.reshape(-1,3,3)[ok].reshape(-1,3)
        normals=np.repeat(normals[ok]/length[ok,None],3,axis=0)
        i=len(doc['nodes'])
        name={'R6':'R6 130 ohm','R9':'R9 20 ohm','C9':'C9 10 pF','C10':'C10 33 pF','L1':'L1 82 nH','L2':'L2 10 ohm'}.get(k,k)
        doc['scenes'][0]['nodes'].append(i)
        doc['nodes'].append(dict(name=name,mesh=i))
        doc['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=2*i,NORMAL=2*i+1),material=i)]))
        color=([.76,.81,.85] if k in ['base','lid'] else [.012,.19,.14] if k=='board' else [.95,.38,.025] if k in ['R6','R9','C9','C10'] else [.03]*3 if k.startswith(('U','R','Q','SW')) else [.61,.4,.2] if k.startswith('C') else [.87,.55,.14] if k=='sma' else [.56,.64,.72])
        doc['materials'].append(dict(pbrMetallicRoughness=dict(baseColorFactor=color+[1],metallicFactor=.65 if k in ['cell','clip','cap','sma'] else .1,roughnessFactor=.45)))
        for v in [a,normals]:
            v=v.astype('<f4')
            doc['accessors'].append(dict(bufferView=len(doc['bufferViews']),componentType=5126,count=len(v),type="VEC3",min=v.min(0).tolist(),max=v.max(0).tolist()))
            doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=v.nbytes,target=34962))
            data.extend(v.tobytes())
    doc['buffers']=[dict(byteLength=len(data))]
    j=json.dumps(doc).encode()
    j+=b' '*(-len(j)%4)
    blob=struct.pack('<4s4I',b'glTF',2,28+len(j)+len(data),len(j),0x4e4f534a)+j+struct.pack('<2I',len(data),0x004e4942)+data
    assert len(blob)==struct.unpack_from('<I',blob,8)[0] and len(doc['nodes'])==len(doc['meshes'])
    print(len(doc['nodes']),len(blob))
    (dst/('exploded.glb' if opened else 'assembled.glb')).write_bytes(blob)
