"""Generate independent order sets. Run from the Rev X checkout with KiCad 10."""
from pathlib import Path
import csv,sys,subprocess,os,tempfile,shutil,zipfile
from parts import ROOT,parts,catalog,dnp,dual
out=ROOT/'jlcpcba'
def dedicated(base):
    if dual:(base/'dual.flag').touch()
    (base/'sma-only.flag').touch()
    for folder in ['assembly','docs','gerber','pcb/PP417.pretty','schematics']:
        (base/folder).mkdir(parents=True,exist_ok=True)
    for f in ['pcb/J1.step','schematics/pulser-417.kicad_pro']:
        shutil.copy(ROOT/f,base/f)
    shutil.copytree(ROOT/'design',base/'design')
    cli=os.environ.get('KICAD_CLI','kicad-cli')
    for name in ['schematic','board','verify']:
        if name=='verify':
            subprocess.run([cli,'pcb','drc','--refill-zones','--save-board','-o','drc.rpt','pcb/pulser-417.kicad_pcb'],cwd=base,check=True)
        subprocess.run([sys.executable,'design/'+name+'.py'],cwd=base,check=True)
def read(path):
    with path.open(encoding='utf8') as f:return list(csv.reader(f))
def write(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
    assert read(path)==rows
def export(base,name,key):
    only=base!=ROOT
    folder=out/name
    folder.mkdir(exist_ok=True,parents=True)
    gerber=folder/(name+'-Gerber.zip')
    shutil.copy(base/'gerber/PP417-X-single-DRAFT.zip',gerber)
    with zipfile.ZipFile(gerber) as z:
        assert z.testzip() is None
        def layer(suffix):return z.read(next(n for n in z.namelist() if n.endswith(suffix)))
        assert (b'C0.850' in layer('-PTH.drl'))== (not only)
        assert layer('.gtp').count(b'D03*')==2  # clip tabs only
        drills=layer('-NPTH.drl')
        assert sorted(line for line in drills.splitlines() if line.startswith(b'X'))==sorted([b'X9.9Y1.8',b'X12.9Y1.8',b'X2.4Y2.4',b'X2.4Y23.1',b'X28.75Y2.4',b'X28.75Y23.1'])
        assert b'C2.300' in drills and b'X31150000Y25500000' in layer('.gm1')
        assert b'X9.9Y1.8'  in layer('-NPTH.drl')
    if only:
        shutil.copy(base/'docs/PP417-X-KiCad.zip',out/'SMA-only-KiCad.zip')
        shutil.copy(base/'docs/top.png',out/'SMA-only-top.png')
    bom=read(base/'assembly/BOM-X-DNP-J1.csv')
    cpl=read(base/'assembly/CPL-X-DNP-J1.csv')
    mpn,code,_,fp=catalog[key]
    bom.append([mpn,'J1','BWSMA_KE_P001' if only else fp,code])
    # EasyEDA library origin at the pad array centre for SMA, centre pin for LEMO.
    # EasyEDA zero faces +X (SMA) or -Y (LEMO). Both point left on this board.
    cpl.append(['J1','2.700' if only else '2.500' if key=='sma' else '4.100',
                '13.100','Top','180' if key=='sma' else '270'])
    refs={r:row[3] for row in bom[1:] for r in row[1].split(',')}
    assert set(refs)==set(parts)-dnp=={row[0] for row in cpl[1:]}
    assert sum(len(row[1].split(',')) for row in bom[1:])==len(parts)-len(dnp)==len(cpl)-1
    assert len(set(refs.values()))==len({catalog[k][1] for ref,(k,*_) in parts.items() if ref not in dnp}) and all(refs.values())
    for row in cpl[1:]:
        r,x,y,side,a=row
        k,_,px,py,angle=parts[r]
        assert refs[r]==catalog[key if r=='J1' else k][1]
        assert side==('Top' if r in ('BT1','J1') else 'Bottom')
        if r=='J1':continue
        assert abs(float(x)-px)<1e-6 and abs(float(y)+py-25.5)<1e-6
        assert int(a)==angle%360
        # Board top view, bottom footprints mirrored in X before rotation.
        if r in ('BT1','U1','U2'):row[4]='90'
        # SW1's KiCad origin is the peg midpoint. EasyEDA origin is 0.55 mm inboard.
        if r in ('U4','U3','Q1'):row[4]='0'
        if r=='SW1':row[2]='2.350'
    write(folder/(name+'-BOM.csv'),bom)
    write(folder/(name+'-CPL.csv'),cpl)
    print(name,len(refs),'placements including',mpn)
if __name__=='__main__':
    subprocess.run([sys.executable,str(ROOT/'design/verify.py')],check=True)
    export(ROOT,'shared-SMA','sma')
    export(ROOT,'shared-LEMO','lemo')
    with tempfile.TemporaryDirectory() as td:
        base=Path(td)
        dedicated(base)
        export(base,'SMA-only','sma')
