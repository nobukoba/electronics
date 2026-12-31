from orders import *
import hashlib
dest=ROOT/'packages'
hashes=[]
def bundle(base,variant):
    for name in ('shared-SMA','shared-LEMO','SMA-only'):
        src=base/'jlcpcba'/name
        key=f'PP417-W-{name}-{variant}-DRAFT'
        ger=src/(name+'-Gerber.zip')
        bom=src/(name+'-BOM.csv')
        cpl=src/(name+'-CPL.csv')
        codes={r:code for m,refs,fp,code in read(bom)[1:] for r in refs.split(',')}
        assert set(codes)=={r[0] for r in read(cpl)[1:]}
        std=variant=='Standard'
        assert len(codes)==(28 if std else 30)
        assert [codes.get(k) for k in ('L1','L2','R9','R6','C9','C12','R10','C14')]==(
            ['C40536204','C22859','C22830','C23018','C1679','C37117',None,None] if std else
            ['C40536204','C5469180','C23345','C31850','C1634','C1634','C21190','C1634'])
        if not std:
            # Reuse the exact Standard fabrication files, changing only the solder stencil.
            merged=base/(name+'-merged.zip')
            with zipfile.ZipFile(ger) as dualzip,zipfile.ZipFile(out/name/ger.name) as fab,zipfile.ZipFile(merged,'w',zipfile.ZIP_DEFLATED) as destzip:
                assert set(fab.namelist())==set(dualzip.namelist())
                for n in fab.namelist():
                    destzip.writestr(n,(dualzip if n.endswith('.gbp') else fab).read(n))
            shutil.copy(merged,ger)
        with zipfile.ZipFile(ger) as z:
            paste=z.read(next(n for n in z.namelist() if n.endswith('.gbp')))
            assert paste.count(b'D03*')==(69 if std else 73)
            for ref in (b'R10',b'C14'):
                assert (b'%TO.C,'+ref+b'*%' in paste)==(not std)
            if not std:
                with zipfile.ZipFile(out/name/ger.name) as other:
                    for n in z.namelist():
                        if not n.endswith('.gbp'):assert z.read(n)==other.read(n)
                    import re
                    def pads(data):
                        return {k:sorted(re.findall(rb'X(\d+)Y(\d+)D03',g)) for k,g in re.findall(rb'%TO.C,([^*]+)\*%(.*?)%TD',data,re.S)}
                    prior=pads(other.read(next(n for n in other.namelist() if n.endswith('.gbp'))))
                    current=pads(paste)
                    assert len(prior)>=26
                    for ref in (b'R10',b'C14'):assert len(current.pop(ref))==2
                    assert prior==current
        notes=(out/'assembly-notes.txt').read_text()
        if not std:notes=notes.split('Standard:')[0]+'Dual: Fit L1 82 nH and L2 27 nH, R10 1k and C14 10 pF.'
        dst=dest/(key+'.zip')
        with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as z:
            for p in (ger,bom,cpl):z.write(p,key+p.name[len(name):])
            z.writestr('READ-FIRST.txt',key+'\n'+notes)
        with zipfile.ZipFile(dst) as z:assert not z.testzip()
        hashes.append(hashlib.sha256(dst.read_bytes()).hexdigest()+'  '+dst.name)
        print(key,len(codes))
bundle(ROOT,'Standard')
with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    for folder in ('assembly','docs','gerber','pcb/PP417.pretty','schematics','jlcpcba'):
        (base/folder).mkdir(parents=True,exist_ok=True)
    for p in ('pcb/J1.step','schematics/pulser-417.kicad_pro'):shutil.copy(ROOT/p,base/p)
    shutil.copytree(ROOT/'design',base/'design')
    (base/'dual.flag').touch()
    for script in ('schematic','board','orders'):
        if script=='orders':
            subprocess.run([os.environ.get('KICAD_CLI','kicad-cli'),'pcb','drc','--refill-zones','--save-board','-o','drc.rpt','pcb/pulser-417.kicad_pcb'],cwd=base,check=True)
        subprocess.run([sys.executable,'design/'+script+'.py'],cwd=base,check=True)
    bundle(base,'Dual')
    shutil.copy(base/'docs/PP417-W-KiCad.zip',ROOT/'docs/PP417-W-Dual-KiCad.zip')
(dest/'SHA256SUMS.txt').write_bytes(('\n'.join(hashes)+'\n').encode())
