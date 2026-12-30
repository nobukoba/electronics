"""Build and check the six Rev U quotation bundles. Run after orders.py and rlc.py."""
from pathlib import Path
import csv, io, hashlib, zipfile
root=Path(__file__).resolve().parents[1]
out=root/'packages'
out.mkdir(exist_ok=True)
def read(path):
    return list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines()))
def data(path):
    b=path.read_bytes()
    return b if path.suffix=='.zip' else b.replace(b'\r\n',b'\n')
def digest(b):return hashlib.sha256(b).hexdigest()
def require(ok,what):
    if not ok:raise ValueError(what)
rows=[]; geometry={}; routing={}
for connector in ['shared-SMA','shared-LEMO','SMA-only']:
    for circuit in ['RC','RLC']:
        key=f'PP417-U-{connector}-{circuit}-DRAFT'
        rc=circuit=='RC'
        d=root/'jlcpcba'/('' if rc else 'RLC')/connector
        ger=d/(connector+'-Gerber.zip')
        prefix=connector+('-' if rc else '-RLC-')
        bom=d/(prefix+'BOM.csv')
        cpl=d/(prefix+'CPL.csv')
        b=read(bom)[1:];p=read(cpl)[1:]
        refs={r:code for _,names,_,code in b for r in names.split(',')}
        positions={r[0]:r[1:] for r in p}
        require(len(refs)==sum(len(r[1].split(',')) for r in b)==len(p)==(29 if rc else 28),key+' count')
        require(refs.keys()==positions.keys(),key+' placements')
        expected={'J1':'C3195418' if connector=='shared-LEMO' else 'C496550',
                  'U4':'C1693617','R5':'C25197','C10':'C92670','C12':'C1662'}
        expected.update(dict(R8='C22936',R9='C22830',R6='C31850',C9='C37117',C14='C1679') if rc else
                        dict(R8='C40536204',R9='C23345',R6='C23018',C9='C1662'))
        require(expected.items()<=refs.items() and ('C14' in refs)==rc,key+' values')
        require(geometry.setdefault(connector,digest(data(ger)))==digest(data(ger)),key+' PCB')
        if rc:routing[connector]=positions
        else:require(positions=={r:v for r,v in routing[connector].items() if r!='C14'},key+' CPL')
        with zipfile.ZipFile(ger) as z:require(z.testzip() is None,key+' inner ZIP')
        contents={f.name:data(f) for f in (ger,bom,cpl)}
        notes=(f'{key}\nQuotation only. Unpack this outer ZIP. Submit the inner Gerber ZIP and the two CSVs together.\n'
               +('RC: 29 placements. Fit 1 ohm at R8 and 6.8 pF at C14.' if rc else
                 'RLC: 28 placements. At R8 fit 82 nH C40536204. C14 is DNP. Suppress C14 paste openings in stencil CAM.')
               +'\n\n'+(root/'jlcpcba/assembly-notes.txt').read_text())
        contents['READ-FIRST.txt']=notes.encode()
        dst=out/(key+'.zip')
        with zipfile.ZipFile(dst,'w') as z:
            for n,blob in contents.items():z.writestr(zipfile.ZipInfo(n),blob)
        with zipfile.ZipFile(dst) as z:
            require(z.testzip() is None and all(z.read(n)==v for n,v in contents.items()),key+' archive')
        rows.append(f'{digest(dst.read_bytes())}  {dst.name}')
        print(key,len(refs),refs['J1'],refs['R8'])
require(geometry['shared-SMA']==geometry['shared-LEMO']!=geometry['SMA-only'],'connector boards')
(out/'SHA256SUMS.txt').write_bytes(('\n'.join(rows)+'\n').encode())
