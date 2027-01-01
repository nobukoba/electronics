"""Local bare-board quotation only. Run with KiCad 10 python.exe."""
import hashlib,os,re,subprocess,sys,tempfile,zipfile
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
if not __debug__:raise SystemExit('Checks require assertions')
cli=Path(sys.executable).with_name('kicad-cli.exe')
pcb='pcb/sg32.kicad_pcb'
def run(*args):
    subprocess.run(args,check=True,stdout=subprocess.DEVNULL if args[0]==cli else None)
run(cli,'sch','erc','--exit-code-violations','-o','schematics/erc.txt','schematics/sg32.kicad_sch')
run(cli,'pcb','drc','--exit-code-violations','--refill-zones','--all-track-errors','-o','pcb/drc.txt',pcb)
for check in ('check','extract','jlc_cpl','fab_check'):run(sys.executable,'design/'+check+'.py')
layers='F.Cu In1.Cu In2.Cu In3.Cu In4.Cu B.Cu F.Mask B.Mask F.Silkscreen B.Silkscreen Edge.Cuts'.split()
ext='gtl g1 g2 g3 g4 gbl gts gbs gto gbo gm1'.split()
with tempfile.TemporaryDirectory() as td:
    dest=td+os.sep
    run(cli,'pcb','export','gerbers','--layers',','.join(layers),'--use-drill-file-origin','--no-netlist','--subtract-soldermask','--check-zones','-o',dest,pcb)
    run(cli,'pcb','export','drill','--format','excellon','--drill-origin','plot','--excellon-separate-th','--excellon-units','mm','-o',dest,pcb)
    import pcbnew as k
    b=k.LoadBoard(str(Path(pcb).resolve()))
    origin=b.GetDesignSettings().GetAuxOrigin()
    assert (origin.x,origin.y)==(100000000,132000000)
    vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
    # Remove legend ink over tented via holes with a 0.18 mm radial margin.
    # This never modifies the mask or copper files. Plot coordinates are nm.
    legend=Path(td)/'sg32-F_Silkscreen.gto'
    data=legend.read_bytes()
    assert b'%FSLAX46Y46*%' in data and data.count(b'M02*')==1
    tool=1+max(int(d) for d in re.findall(rb'%ADD(\d+)',data))
    assert all(v.GetDrillValue()==200000 for v in vias)
    flashes=sorted((v.GetPosition().x-origin.x,origin.y-v.GetPosition().y) for v in vias)
    assert all(0<x<90000000 and 0<y<72000000 for x,y in flashes)
    clear=['G04 SG32 legend via clearances*','%LPC*%',f'D{tool}*','G01*']
    clear.extend(f'X{x}Y{y}D03*' for x,y in flashes)
    clear+=['%LPD*%','M02*']
    data=data.replace(b'G04 APERTURE END LIST*',f'%ADD{tool}C,0.560000*%\nG04 APERTURE END LIST*'.encode())
    assert f'%ADD{tool}C,'.encode() in data
    legend.write_bytes(data.replace(b'M02*','\n'.join(clear).encode()))
    print('Silk via clearances',len(flashes))
    files=[]
    for i,(layer,suffix) in enumerate(zip(layers,ext),1):
        f=Path(td)/('sg32-'+layer.replace('.','_')+'.'+suffix)
        s=f.read_text(encoding='utf8')
        assert '%MOMM*%' in s and s.rstrip().endswith('M02*') and '%TO.N,' not in s
        if i<=6: assert f'FileFunction,Copper,L{i},' in s and 'D01*' in s
        if suffix=='gm1':
            xy=[(int(x),int(y)) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*',s)]
            assert (0,0) in xy and (90000000,72000000) in xy
            assert len(xy)==8 and len(set(xy))==4
            assert all(xy.count(q)==2 for q in xy)
            assert [max(a)-min(a) for a in zip(*xy)]==[90000000,72000000]
        files.append(f)
    for kind in ['PTH','NPTH']:
        f=Path(td)/('sg32-'+kind+'.drl')
        s=f.read_text(encoding='ascii')
        assert s.startswith('M48') and 'METRIC' in s and ',1,6,'+kind in s and s.rstrip().endswith('M30')
        assert ('FileFunction,NonPlated,' if kind=='NPTH' else 'FileFunction,Plated,') in s
        assert s.count('G85')==(0 if kind=='NPTH' else 7)
        assert len(re.findall('^X',s,re.M))==(8 if kind=='NPTH' else 459)
        if kind=='NPTH':
            # JLC mechanical layer, closed circular profiles at finished diameter.
            holes=[]
            for pad in b.GetPads():
                if pad.GetAttribute()!=k.PAD_ATTRIB_NPTH:continue
                pos=pad.GetPosition()-origin
                d=pad.GetDrillSize()
                assert d.x==d.y and not d.x%2
                holes.append((pos.x,-pos.y,d.x//2))
            assert len(set(holes))==len(holes)==8
            outline=files[-2]
            assert outline.suffix=='.gm1'
            src=outline.read_text()
            assert src.count('M02*')==1 and '%ADD10C,0.050000*%' in src
            cuts=['G04 Eight non-plated round holes - finished profiles*','D10*','G75*']
            for x,y,r in sorted(holes):
                cuts.extend([f'G01*',f'X{x+r}Y{y}D02*','G03*',f'X{x-r}Y{y}I{-r}J0D01*',f'X{x+r}Y{y}I{r}J0D01*'])
            outline.write_text(src.replace('M02*','\n'.join(cuts+['G01*','M02*'])))
        print(kind,len(re.findall('^X',s,re.M)),'drill/slot records')
        if kind=='PTH':files.append(f)
    folder=Path('jlcpcba')
    z=next(p for i in range(1,10000) if not (p:=folder/f'SG32-RevA-QUOTE-{i:02}.zip').exists())
    with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED) as archive:
        for f in files:archive.write(f,f.name)
    with zipfile.ZipFile(z) as archive:
        assert archive.testzip() is None and len(archive.namelist())==12
    paths=[z,Path('assembly/BOM-without-J1.csv'),Path('assembly/CPL-without-J1.csv'),Path('assembly/BOM-A-DRAFT.csv'),Path('assembly/CPL-A-DRAFT.csv'),Path('assembly/CPL-JLC-DRAFT.csv'),Path(pcb),Path('pcb/sg32.kicad_pro'),Path('pcb/sg32.kicad_dru'),Path('pcb/geometry.json')]
    z.with_suffix('.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix()+'\n' for f in paths))
    print('LOCAL QUOTE ONLY',z)
