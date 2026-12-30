from orders import out,read,write,parts,catalog,shutil
# Same PCB, alternative loading. R8 uses the 0603 inductor, C14 is empty.
change={'R8':'82nH','R6':'3k9','R9':'22','C9':'3p9'}
for name in ['SMA-only','shared-SMA','shared-LEMO']:
    src=out/name
    dst=out/'RLC'/name
    dst.mkdir(parents=True,exist_ok=True)
    ger=name+'-Gerber.zip'
    shutil.copy(src/ger,dst/ger)
    assert (src/ger).read_bytes()==(dst/ger).read_bytes()
    bom=read(src/(name+'-BOM.csv'))
    pos=read(src/(name+'-CPL.csv'))
    orig={r:(m,fp,c) for m,refs,fp,c in bom[1:] for r in refs.split(',')}
    assert set(orig)==set(parts) and orig['C14'][2]=='C1679' and orig['R8'][2]=='C22936'
    refs=orig.copy()
    del refs['C14']
    for ref,key in change.items():
        m,c,_,fp=catalog[key]
        refs[ref]=m,fp,c
    groups={}
    for ref,info in refs.items():groups.setdefault(info,[]).append(ref)
    newpos=[r for r in pos if r[0]!='C14']
    assert {r[0] for r in newpos[1:]}==set(refs) and len(newpos)==29 and len(groups)==20
    assert refs['R8'][2]=='C40536204'
    write(dst/(name+'-RLC-BOM.csv'),[bom[0]]+[[m,','.join(sorted(rr)),fp,c] for (m,fp,c),rr in groups.items()])
    write(dst/(name+'-RLC-CPL.csv'),newpos)
    print(name,'RLC: 28 parts, C14 DNP, R8 = 82 nH')
