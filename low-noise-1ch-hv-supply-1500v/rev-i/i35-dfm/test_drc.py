"""Regression test on disposable copies of the I.35 KiCad project."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

src = Path(sys.argv[1])
cli = sys.argv[2] if len(sys.argv)>2 else 'kicad-cli'
with tempfile.TemporaryDirectory() as tmp:
    pcb = Path(tmp)/'HV01-I35.kicad_pcb'
    shutil.copy(src/pcb.with_suffix('.kicad_pro').name, tmp)
    shutil.copy(Path(__file__).with_name('HV01-I35.kicad_dru'), tmp)
    shutil.copytree(src/'HV01.pretty', Path(tmp)/'HV01.pretty')
    shutil.copy(src/'fp-lib-table',tmp)
    original = (src/pcb.name).read_text(encoding='utf8')
    def run(text):
        pcb.write_text(text, encoding='utf8')
        report = pcb.with_suffix('.json')
        subprocess.run([cli,'pcb','drc','--format','json','-o',str(report),str(pcb)],check=True)
        data = json.loads(report.read_text(encoding='utf8'))
        if data['unconnected_items']:
            raise ValueError('unconnected')
        return data['violations']
    def expect(items, name, n):
        count = sum(name in x['description'] for x in items)
        print(name, count)
        if count!=n:
            raise ValueError((name,n,count))
    base = run(original)
    if any(x['severity']!='warning' for x in base):
        raise ValueError('baseline errors')
    expect(base,'HV01 R3 J1 slot',4)
    expect(base,'HV01 R3 via ring',0)
    modified = re.sub(r'(\(via\s+\(at [^)]+\)\s+\(size 0\.55\)\s+\(drill )0\.3\)',r'\g<1>0.32)',original,count=1)
    changed = run(modified.replace('(drill oval 0.65 1.4)','(drill oval 0.65 1.29)'))
    print([x['description'] for x in changed if x not in base][:5])
    expect(changed,'HV01 R3 via ring',1)
    expect(changed,'HV01 plated slot ratio',2)
