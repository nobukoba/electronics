from orders import read,out,parts,catalog
from pathlib import Path
import io,csv,zipfile,hashlib
base=out.parent
dest=base/'packages'
dest.mkdir(exist_ok=True)
def as_csv(rows):
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows(rows)
    return buf.getvalue().encode()
options={'Dual':{},'RLC':{'L2':'5R1','R6':'3k9','R10':None,'C14':None,'C9':'3p9','C12':'3p9'},'RC':{'L1':'1R','L2':'5R1','R9':'18','R10':None,'C14':'6p8','C9':'1p','C12':'3p9'}}
notes={'Dual':'L1 82 nH, L2 27 nH. Fit R10 and C14.',
       'RC':'L1 is a 1 ohm resistor, L2 is 5.1 ohms. Do not fit R10. Suppress R10 paste.',
       'RLC':'L1 82 nH, L2 is 5.1 ohms. Omit R10 and C14 and suppress both paste openings.'}
sumlines=[]
for name in ('SMA-only','shared-SMA','shared-LEMO'):
    src=out/name
    bom=read(src/(name+'-BOM.csv'))
    pos=read(src/(name+'-CPL.csv'))
    ger=src/(name+'-Gerber.zip')
    with zipfile.ZipFile(ger) as z:assert z.testzip() is None
    original={r:(mpn,fp,code) for mpn,refs,fp,code in bom[1:] for r in refs.split(',')}
    assert set(original)==set(parts) and len(parts)==30
    for option,updates in options.items():
        refs=original.copy()
        for r,k in updates.items():
            if k is None:del refs[r]
            else:
                m,c,_,fp=catalog[k]
                refs[r]=m,fp,c
        groups={}
        for ref,val in refs.items():groups.setdefault(val,[]).append(ref)
        rows=[bom[0]]+[[m,','.join(sorted(rr)),fp,c] for (m,fp,c),rr in groups.items()]
        pp=[pos[0]]+[r for r in pos[1:] if r[0] in refs]
        assert {r[0] for r in pp[1:]}==set(refs)
        assert len(pp)-1==len(refs)=={'Dual':30,'RC':29,'RLC':28}[option]
        assert [refs[r][2] for r in ['L1','L2']]=={'Dual':['C40536204','C5469180'],'RC':['C22936','C25197'],'RLC':['C40536204','C25197']}[option]
        key='PP417-V-'+name+'-'+option+'-DRAFT'
        data={ger.name:ger.read_bytes(),key+'-BOM.csv':as_csv(rows),key+'-CPL.csv':as_csv(pp),'READ-FIRST.txt':(key+'\n'+notes[option]+'\n'+(out/'assembly-notes.txt').read_text().replace('Fit both inductors and C14.',notes[option])).encode()}
        dst=dest/(key+'.zip')
        with zipfile.ZipFile(dst,'w') as z:
            for n,b in data.items():z.writestr(zipfile.ZipInfo(n),b)
        with zipfile.ZipFile(dst) as z:assert z.testzip() is None and all(z.read(k)==v for k,v in data.items())
        sumlines.append(hashlib.sha256(dst.read_bytes()).hexdigest()+'  '+dst.name)
        print(key,len(refs))
(dest/'SHA256SUMS.txt').write_bytes(('\n'.join(sumlines)+'\n').encode())
