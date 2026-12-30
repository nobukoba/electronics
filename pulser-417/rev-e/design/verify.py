"""Check KiCad sources, collect a conventional single-folder project, export JLC drafts."""
from parts import *
import os, tempfile, shutil, subprocess, zipfile, xml.etree.ElementTree as ET

def cli(*args):
    proc=subprocess.run([os.getenv('KICAD_CLI','kicad-cli'),*map(str,args)],capture_output=True)
    if proc.returncode:
        for f in Path(args[-1]).parent.parent.glob('*.rpt'): print(f.read_text(encoding='utf8')[:800])
        raise RuntimeError((proc.stdout+proc.stderr).decode(errors='replace')[-400:])
    return proc.stdout.decode(errors='replace').strip()
def csvfile(name,header,rows):
    with (ROOT/'assembly'/name).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
def archive(path,folder,files):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files):
            if f.is_file(): z.write(f,f.relative_to(folder).as_posix())
    with zipfile.ZipFile(path) as z: assert z.testzip() is None
def build(tmp):
    # Work on copies to avoid rewriting the editable originals during validation.
    project=tmp/'pulser-417'
    project.mkdir()
    for file in ['pulser-417.kicad_sch','sym-lib-table','PP417.kicad_sym']:
        shutil.copy(SCH/file,project)
    for file in ['pulser-417.kicad_pro','pulser-417.kicad_pcb','fp-lib-table']:
        shutil.copy(PCB/file,project)
    shutil.copytree(PCB/'PP417.pretty',project/'PP417.pretty')
    shutil.copy(PCB/'J1.step',project)
    sch=project/'pulser-417.kicad_sch'
    pcb=project/'pulser-417.kicad_pcb'
    print('KiCad',cli('version'))
    for args in [('sch','erc','--exit-code-violations','-o',tmp/'erc.rpt',sch),
                 ('pcb','drc','--exit-code-violations','--all-track-errors','--refill-zones','--schematic-parity','-o',tmp/'drc.rpt',pcb)]:
        print(cli(*args))
    cli('sch','export','netlist','--format','kicadxml','-o',tmp/'schematic.xml',sch)
    xml=ET.parse(tmp/'schematic.xml')
    pins={(node.get('ref'),int(node.get('pin'))):n.get('name') for n in xml.findall('./nets/net') for node in n.findall('node')}
    expected={(ref,i):net for ref,(_,ns,*_) in parts.items() for i,net in enumerate(ns,1)}
    assert pins==expected
    omit={'J1'}
    grouped={}
    for comp in xml.findall('./components/comp'):
        ref=comp.get('ref')
        key=parts[ref][0]
        data={f.get('name'):f.text for f in comp.findall('fields/field')}
        mpn,code,maker,fp=catalog[key]
        assert data['MPN']==mpn and (data.get('LCSC') or '')==code and data['Manufacturer']==maker
        if ref in omit: continue
        grouped.setdefault(key,[]).append(ref)
    cli('pcb','export','pos','--format','csv','--units','mm','--side','both','--use-drill-file-origin','-o',tmp/'pos.csv',pcb)
    pos=[]
    with (tmp/'pos.csv').open() as f:
        for row in csv.DictReader(f):
            ref=row['Ref']
            key,_,x,y,a=parts[ref]
            assert catalog[key][3]==row['Package']
            assert abs(float(row['PosX'])-x)<1e-5 and abs(float(row['PosY'])-24.8+y)<1e-5
            assert (float(row['Rot'])-a)%360==0 and row['Side']==('top' if ref in ('BT1','J1') else 'bottom')
            if ref in omit:
                jpos=[ref,f'{x:.3f}',f'{24.8-y:.3f}','Top',a%360]
                continue
            pos.append([ref,f'{x:.3f}',f'{24.8-y:.3f}',row['Side'].capitalize(),a%360])
    assert sorted(ref for g in grouped.values() for ref in g)==sorted(r[0] for r in pos)==sorted(set(parts)-omit)
    csvfile('select-one.csv',['Ref','Maker','MPN','Source'],[[r,catalog[k][2],catalog[k][0],source(k)] for r,k in [('J1','sma'),('J1','lemo')]])
    print(len(pins),'pins,',len(pos),'placements,',len(grouped),'order codes checked')
    csvfile('CPL-E-LEMO-DNP-J1.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],pos)
    csvfile('BOM-E-LEMO-DNP-J1.csv',['Comment','Designator','Footprint','LCSC Part #'],
            [[catalog[k][0],','.join(sorted(rs)),catalog[k][3],catalog[k][1]] for k,rs in grouped.items()])
    csvfile('parts-E.csv',['Refs','Qty','Value','Manufacturer','MPN','LCSC','JLCPCB'],
            [[','.join(rs),len(rs),value(k),catalog[k][2],catalog[k][0],catalog[k][1],'https://jlcpcb.com/partdetail/'+catalog[k][1]] for k,rs in grouped.items()])
    assert jpos==['J1','4.100','12.400','Top',180]
    csvfile('CPL-E-SMA.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],pos+[jpos])
    csvfile('BOM-E-SMA.csv',['Comment','Designator','Footprint','LCSC Part #'],
            [[catalog[k][0],','.join(sorted(rs)),catalog[k][3],catalog[k][1]] for k,rs in {**grouped,'sma':['J1']}.items()])
    cli('sch','export','pdf','-o',ROOT/'docs/circuit.pdf',sch)
    for side in ('top','bottom'):
        cli('pcb','render','--width','1100','--height','850','--zoom','.68','--side',side,'--quality','basic','--background','opaque','-o',ROOT/'docs'/(side+'.png'),pcb)
    ger=tmp/'gerber'
    ger.mkdir()
    cli('pcb','export','gerbers','--use-drill-file-origin','--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts','-o',str(ger)+os.sep,pcb)
    cli('pcb','export','drill','--format','excellon','--drill-origin','plot','--excellon-separate-th','--output',str(ger)+os.sep,pcb)
    print(sorted(f.name for f in ger.iterdir()))
    assert len(list(ger.glob('*.drl')))==2
    for ext in ('gtl','gbl','gts','gbs','gtp','gbp','gto','gbo','gm1'):
        data=next(ger.glob('*.'+ext)).read_bytes()
        assert b'%FS' in data and b'%MOMM*%' in data and data.strip().endswith(b'M02*'),ext
    archive(ROOT/'gerber/PP417-E-single-DRAFT.zip',ger,[p for p in ger.iterdir() if p.suffix!='.gbrjob'])
    archive(ROOT/'docs/PP417-E-KiCad.zip',tmp,[p for p in project.rglob('*') if not p.name.endswith(('.prl','.kicad_prl','.lck'))])
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: build(Path(d))
