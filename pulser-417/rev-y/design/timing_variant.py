"""Build a shared SMA timing option on the existing Rev Y copper, without touching Rev Y."""
from pathlib import Path
import re,os,sys,csv,tempfile,shutil,subprocess,zipfile,hashlib
root=Path(__file__).resolve().parents[1]
keep='--keep-r7' in sys.argv
version='Y1K' if keep else 'Y1'
dest=root/'timing'
if keep:dest=dest/'keep-r7'
dest.mkdir(exist_ok=True)
original=root/'jlcpcba/shared-SMA'
opt={'R2':'560','C2':'10p','R7':'47k'}
codes={'R2':'C23204','C2':'C1634','R7':'C25819'}
if keep:
    del opt['R7'],codes['R7']
    (dest/'Y1K.cir').write_text((root/'timing/Y1.cir').read_text().replace('Rev Y1,','Rev Y1K,').replace('R7 pin vp 47000','R7 pin vp 22000'))
fab='--fab' in sys.argv
guard=fab or '--guard5' in sys.argv
short5=guard or '--short5' in sys.argv
heavy=short5 or '--load5' in sys.argv
match=heavy or '--match' in sys.argv
if match:
    assert not keep
    version='Y1H' if heavy else 'Y1M'
    dest=root/('timing/multi/Y1H' if heavy else 'timing/match/Y1M')
    dest.mkdir(parents=True,exist_ok=True)
    opt=dict(R2='560',C2='10p',R9='20',R6='130',C9='10p',C10='33p')
    codes=dict(R2='C23204',C2='C1634',R9='C22950',R6='C22796',C9='C1634',C10='C1663')
    additions={'20':('0603WAF200JT5E','C22950','UNI-ROYAL','R0603'),
               '130':('0603WAF1300T5E','C22796','UNI-ROYAL','R0603')}
    source=(root/'timing/keep-r7/Y1K.cir').read_text()
    for a,b in [('Rev Y1K','Rev Y1M'),('pad9 post 47','pad9 post 20'),('match vp 3900','match vp 130'),('rC9 vp 6.8p','rC9 vp 10p'),('rC10 ac 27p','rC10 ac 33p')]:
        assert source.count(a)==1
        source=source.replace(a,b)
    if heavy:
        opt.update(R9='18',R6='91',C10='43p')
        codes.update(R9='C22830',R6='C25199',C10='C1670')
        additions.update({'91':('0603WAF910JT5E','C25199','UNI-ROYAL','R0603'),
                          '43p':('0603CG430J500NT','C1670','FH','C0603')})
        # Reproducible public reference only. The local coil fit is inserted by multi_run.
        source=(dest.parent/'seven.cir').read_text().replace('Rev Y1M','Rev Y1H').replace('pad9 post 20','pad9 post 18').replace('match vp 130','match vp 91').replace('rC10 ac 33p','rC10 ac 43p')
    if short5:
        version='Y1S'
        dest=root/'timing/short5/Y1S'
        dest.mkdir(parents=True,exist_ok=True)
        opt.update(R2='750',R7='10k',R9='4R7',R6='75',L1='68nH',L2='22',C9='3p9',C10='39p',C12='4p7')
        additions.update({'750':('0603WAF7500T5E','C23241','UNI-ROYAL','R0603'),
                          '10k':('0603WAF1002T5E','C25804','UNI-ROYAL','R0603'),
                          '4R7':('0603WAF470KT5E','C23164','UNI-ROYAL','R0603'),
                          '75':('0603WAF750JT5E','C4275','UNI-ROYAL','R0603'),
                          '22':('0603WAF220JT5E','C23345','UNI-ROYAL','R0603_RF'),
                          '68nH':('LQW18AN68NG00D','C86135','Murata','L0603'),
                          '39p':('0603CG390J500NT','C1666','FH','C0603'),
                          '4p7':('0603CG4R7C500NT','C1669','FH','C0603')})
        codes.update({k:additions[v][1] for k,v in opt.items() if v in additions})
        codes['C9']='C1662'
        # Public netlist requires a local model include. See short_final.py.
        source=source.replace('Rev Y1H','Rev Y1S').replace('LQW18AN82NG00D: Qmin 34 at 150 MHz, SRFmin 2 GHz, lumped estimate','LQW18AN68NG00D, fit generated locally')
        source=source.split('L1 ac coil')[0]+'.include coil68.inc\nLpad5'+source.split('Lpad5')[1]
        for a,b in [('pad9 post 18','pad9 post 4.7'),('match vp 91','match vp 75'),('rC9 vp 10p','rC9 vp 3.9p'),('rC10 ac 43p','rC10 ac 39p'),('c12 vp 1p','c12 vp 4.7p'),('pad5 match 10','pad5 match 22'),('clk delay 560','clk delay 750'),('pin vp 22000','pin vp 10000'),('Rscope front vp 50','Cinstrument front vp 5p\nRscope front vp 50')]:
            assert source.count(a)==1
            source=source.replace(a,b)
    if guard:
        version='Y1G'
        dest=root/'timing/short5/stability/Y1G'
        dest.mkdir(parents=True,exist_ok=True)
        opt.update(C9='2p2')
        additions['2p2']=('0603CG2R2C500NT','C1651','FH','C0603')
        codes['C9']='C1651'
        assert source.count('rC9 vp 3.9p')==1
        source=source.replace('Rev Y1S','Rev Y1G').replace('rC9 vp 3.9p','rC9 vp 2.2p')
    if fab:
        version='Y1F'
        dest=root/'timing/short5/stability/fab/Y1F'
        dest.mkdir(parents=True,exist_ok=True)
        opt['R7']='5k6'
        additions['5k6']=('0603WAF5601T5E','C23189','UNI-ROYAL','R0603')
        codes['R7']='C23189'
        assert source.count('R7 pin vp 10000')==1
        source=source.replace('Rev Y1G','Rev Y1F').replace('R7 pin vp 10000','R7 pin vp 5600')
    (dest/(version+'.cir')).write_text(source)
def readbom(p):
    with p.open(encoding='utf-8-sig') as f:
        return {r:code for mpn,refs,pkg,code in list(csv.reader(f))[1:] for r in refs.split(',')}
def layers(p):
    with zipfile.ZipFile(p) as z:
        return {k:[s for s in z.read(k).splitlines() if not s.startswith((b'%TF.CreationDate',b'G04 Created by KiCad',b'G04 CreationDate',b'; DRILL file',b'; #@! TF.CreationDate',b'G04 #@! TF.CreationDate'))] for k in z.namelist() if not k.endswith('.gbrjob')}
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    for path in ['pcb/PP417.pretty','schematics','docs','gerber','assembly','jlcpcba']:
        (work/path).mkdir(parents=True,exist_ok=True)
    shutil.copytree(root/'design',work/'design')
    for path in ['pcb/J1.step','schematics/pulser-417.kicad_pro']:
        shutil.copy(root/path,work/path)
    extra=('0603WAF4702T5E','C25819','UNI-ROYAL','R0603')
    with (work/'design/parts.py').open('a') as f:
        f.write(f"\ncatalog['47k']={extra!r}\n")
        if match:f.write(f'catalog.update({additions!r})\n')
        f.write(f'\nfor ref,k in {opt!r}.items():parts[ref]=(k,*parts[ref][1:])\n')
    sch=work/'design/schematic.py'
    sch.write_text(sch.read_text().replace('REV Y     |',f'REV {version}    |').replace('(rev "Y")',f'(rev "{version}")'))
    if short5:sch.write_text(sch.read_text().replace('L2 = 10 ohm','L2 = 22 ohm'))
    def run(*cmd):subprocess.run(cmd,cwd=work,check=True)
    run(sys.executable,'design/schematic.py')
    # Use the released board as is. Only assembly fields change.
    for filename in ('fp-lib-table','pulser-417.kicad_pro'):
        shutil.copy(root/'pcb'/filename,work/'pcb'/filename)
    shutil.copytree(root/'pcb/PP417.pretty',work/'pcb/PP417.pretty',dirs_exist_ok=True)
    from parts import catalog,value
    catalog["47k"]=extra
    if match:catalog.update(additions)
    board=(root/'pcb/pulser-417.kicad_pcb').read_text(encoding='utf8')
    for ref,key in opt.items():
        mpn,code,maker,_=catalog[key]
        i=board.index(f'(property "Reference" "{ref}"')
        j=board.index('(pad "',i)
        block=board[i:j]
        for k,v in [('Value',value(key)),('Datasheet','https://jlcpcb.com/partdetail/'+code),('MPN',mpn),('LCSC',code),('Manufacturer',maker)]:
            block,n=re.subn(r'(property "'+k+r'" ")[^"]*"',lambda m:m[1]+v+'"',block)
            assert n==1
        board=board[:i]+block+board[j:]
    (work/'pcb/pulser-417.kicad_pcb').write_text(board,encoding='utf8')
    run(os.getenv('KICAD_CLI','kicad-cli'),'pcb','drc','-o','drc.rpt','pcb/pulser-417.kicad_pcb')
    run(sys.executable,'design/verify.py')
    run(sys.executable,'-c','import sys;sys.path.insert(0,"design");from orders import *;export(ROOT,"shared-SMA","sma")')
    folder=work/'jlcpcba/shared-SMA'
    def target(ext):return 'shared-SMA-'+ext
    old=readbom(original/target('BOM.csv'))
    bom=folder/target('BOM.csv')
    new=readbom(bom)
    assert new=={**old,**codes} and len(new)==32
    assert (folder/target('CPL.csv')).read_bytes()==(original/target('CPL.csv')).read_bytes()
    a,b=[layers(q/target('Gerber.zip')) for q in (original,folder)]
    for k in a:
        if a[k]!=b[k]:
            print(k,list(set(a[k])-set(b[k]))[:3],list(set(b[k])-set(a[k]))[:3])
    assert a==b
    shutil.copy(work/'docs/circuit.pdf',dest/f'circuit-{version}.pdf')
    shutil.copy(work/'docs/PP417-Y-KiCad.zip',dest/f'PP417-{version}-KiCad.zip')
    shutil.copy(bom,dest/f'{version}-BOM.csv')
    package=dest/f'PP417-{version}-shared-SMA-Standard-DRAFT.zip'
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
        for ext in ('Gerber.zip','BOM.csv','CPL.csv'):
            z.write((folder if ext=='BOM.csv' else original)/target(ext),version+'-'+ext)
    with zipfile.ZipFile(package) as z:assert z.testzip() is None
    (dest/'SHA256SUMS.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(dest.glob('*.zip'))))
    print('PASS: 32 placements. Unchanged Gerber layers, drill and CPL')
