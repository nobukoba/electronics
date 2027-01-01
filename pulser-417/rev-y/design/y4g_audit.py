"""Audit the exact Y4G KiCad source bundle. Extra warnings are expected, never suppressed."""
from pathlib import Path
import tempfile,subprocess,os,json,csv,zipfile,re,collections
import xml.etree.ElementTree as ET
base=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
out=base/'bottom-only/final'
cli=os.getenv('KICAD_CLI','kicad-cli')
with tempfile.TemporaryDirectory() as name:
    tmp=Path(name)
    with zipfile.ZipFile(base/'Y4G-KiCad.zip') as z:
        assert z.testzip() is None
        z.extractall(tmp)
    project=tmp/'pulser-417'
    for f in base.glob('*.kicad_*'):
        assert f.read_bytes()==(project/f.name).read_bytes()
    sch=project/'pulser-417.kicad_sch'
    pcb=sch.with_suffix('.kicad_pcb')
    pro=sch.with_suffix('.kicad_pro')
    def run(*args):
        subprocess.run([cli,*args],check=True,cwd=project)
    for strict in [False,True]:
        if strict:
            s=json.loads(pro.read_text())
            s['erc']={'rule_severities':dict.fromkeys('footprint_filter four_way_junction simulation_model_issue single_global_label'.split(),'warning')}
            s['board']['design_settings']['rule_severities']=dict.fromkeys('footprint_filters_mismatch footprint_type_mismatch missing_courtyard track_not_centered_on_via tuning_profile_track_geometries'.split(),'warning')
            pro.write_text(json.dumps(s))
        for typ,cmd,file in [('erc',['sch','erc'],sch),('drc',['pcb','drc','--schematic-parity'],pcb)]:
            report=tmp/'check.rpt'
            run(*cmd,'--severity-all',*([] if strict else ['--exit-code-violations']),'-o',report,file)
            text=report.read_text('utf8').replace(str(tmp),'review')
            labels=collections.Counter(re.findall(r'^\[([^\]]+)\]',text,re.M))
            if strict:
                assert labels==({'single_global_label':12,'four_way_junction':8} if typ=='erc' else {'missing_courtyard':16}),labels
                if typ=='drc':
                    assert set(re.findall(r'Footprint ((?:TP|H)\d+)\b',text))=={f'TP{i+1}' for i in range(12)}|{f'H{i+1}' for i in range(4)}
            else:assert not labels
            (out/(('extended-' if strict else '')+typ+'.txt')).write_text(text.rstrip()+'\n',encoding='utf8')
    net=tmp/'net.xml'
    run('sch','export','netlist','--format','kicadxml','-o',net,sch)
    root=ET.parse(net)
    nodes={n.get('name'):sorted(x.get('ref')+'.'+x.get('pin') for x in n.findall('node')) for n in root.findall('.//net')}
    assert all(len(lst)>1 or k.startswith('unconnected-(SW1-OFF') for k,lst in nodes.items())
    assert sum(map(len,nodes.values()))==96
    for ref,seq in {'U1':'TIME EN VEE CLK GND','U2':'GND DELAY VEE INV GND','U3':'INV CLK VEE LOGIC GND','U4':'VIN VEE VIN VEE GND','U5':'VEE EN VIN','Q1':'BASE VEE PIN','J1':'GND GND GND GND OUT','BT1':'BAT_P VEE BAT_P'}.items():
        for idx,k in enumerate(seq.split(),1): assert f'{ref}.{idx}' in nodes[k]
    with (out/'net-pins.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['net','pin_count','pins'])
        for k,lst in sorted(nodes.items()):w.writerow([k,len(lst),' '.join(lst)])
