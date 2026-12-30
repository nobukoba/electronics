"""Use Rev T bare boards with alternate RC assembly. No geometry edits."""
from pathlib import Path
import os,csv,shutil,tempfile,subprocess,sys,xml.etree.ElementTree as ET
from values import rc
here=Path(__file__).resolve().parent
base=here.parent
sys.path.insert(0,str(base/'design'))
from parts import parts,catalog
assert rc==(10,3900,1,27,10,5.1,10)
change={'R5':'10','R9':'10','L1':'5R1','C9':'1p','C12':'10p'}
def read(path):
    with path.open(encoding='utf8') as f:return list(csv.reader(f))
def expand(rows):
    items={ref:(mpn,fp,code) for mpn,refs,fp,code in rows[1:] for ref in refs.split(',')}
    assert len(items)==sum(len(r[1].split(',')) for r in rows[1:])==28
    return items
for kind in ('SMA-only','shared-SMA','shared-LEMO'):
    src=base/'jlcpcba'/kind
    out=here/'jlcpcba'/kind
    out.mkdir(exist_ok=True,parents=True)
    for suffix in ['Gerber.zip','CPL.csv']:
        path=src/(kind+'-'+suffix)
        shutil.copy(path,out/path.name)
        assert path.read_bytes()==(out/path.name).read_bytes()
    bom=src/(kind+'-BOM.csv')
    original=expand(read(bom))
    assert original['L1'][2]=='C40536204'
    assert set(original)==set(parts)=={r[0] for r in read(out/(kind+'-CPL.csv'))[1:]}
    updated=original.copy()
    groups={}
    for r in updated:
        if r in change:
            mpn,code,_,fp=catalog[change[r]]
            updated[r]=(mpn,fp,code)
        groups.setdefault(updated[r],[]).append(r)
    assert {k for k in updated if original[k]!=updated[k]}==set(change)
    assert updated['L1']==('0603WAF510KT5E','R0603','C25197')
    assert all(v[2]!='C40536204' for v in updated.values())
    target=out/(kind+'-RC-BOM.csv')
    with target.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(read(bom)[0])
        for (mpn,fp,code),refs in groups.items():w.writerow([mpn,','.join(sorted(refs)),fp,code])
    assert expand(read(target))==updated
    shutil.copy(bom,out/(kind+'-RLC-BOM.csv'))
    print(kind,len(updated),len(groups),'RC codes, matched')
cli=os.getenv('KICAD_CLI','kicad-cli')
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    (tmp/'schematics').mkdir()
    (tmp/'design').mkdir()
    s=(base/'design/parts.py').read_text()
    s+='\nfor ref,k in '+repr(change)+'.items():parts[ref]=(k,*parts[ref][1:])\n'
    (tmp/'design/parts.py').write_text(s)
    s=(base/'design/schematic.py').read_text().replace("key='LDO'","key='R' if r=='L1' else 'LDO'").replace('L1 / C12 shape pulse. Verify at 50 ohms.','RC option: fit 5R1 at L1. No inductor.').replace('REV T ','REV T RC ').replace('(rev "T")','(rev "T-RC")')
    (tmp/'design/schematic.py').write_text(s)
    subprocess.run([sys.executable,tmp/'design/schematic.py'],check=True)
    sch=tmp/'schematics/pulser-417.kicad_sch'
    for name in ['pulser-417.kicad_pro','fp-lib-table']:
        shutil.copy(base/'pcb'/name,sch.parent/name)
    shutil.copytree(base/'pcb/PP417.pretty',sch.parent/'PP417.pretty')
    def kicad(*args):subprocess.run([cli,'sch',*args],check=True)
    try:kicad('erc','--exit-code-violations','-o',tmp/'erc.rpt',sch)
    except subprocess.CalledProcessError:
        print((tmp/'erc.rpt').read_text()[:600])
        raise
    kicad('export','netlist','--format','kicadxml','-o',tmp/'net.xml',sch)
    xml=ET.parse(tmp/'net.xml')
    pins={(n.get('ref'),int(n.get('pin'))):net.get('name') for net in xml.findall('./nets/net') for n in net.findall('node')}
    assert pins=={(r,i):net for r,(_,ns,*_) in parts.items() for i,net in enumerate(ns,1)}
    for c in xml.findall('./components/comp'):
        ref=c.get('ref')
        if ref in change:assert c.find('value').text==change[ref]
    kicad('export','pdf','-o',here/'RC.pdf',sch)
    shutil.copy(sch,here/'RC.kicad_sch')
