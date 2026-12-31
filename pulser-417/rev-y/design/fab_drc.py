"""DRC under line-width stress on a temporary copy, without repouring planes."""
from pathlib import Path
import csv, json, os, re, subprocess, tempfile, zipfile
from collections import Counter

root = Path(__file__).resolve().parents[1]
folder = root/'timing/short5/stability'
out = folder/'fab'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(folder/'Y1G/PP417-Y1G-KiCad.zip') as z:
        z.extractall(tmp)
    work = Path(tmp)/'pulser-417'
    path = work/'pulser-417.kicad_pcb'
    board = path.read_text(encoding='utf8')
    data = []
    for factor in [1,.8,1.2]:
        def scale(m):
            return m[1]+str(round(float(m[2])*factor,6))
        text,n = re.subn(r'(\(segment\s+\(start [^)]+\)\s+\(end [^)]+\)\s+\(width )([.0-9]+)',scale,board)
        assert n==board.count('(segment\n') and n>20,n
        path.write_text(text,encoding='utf8')
        subprocess.run([os.environ.get('KICAD_CLI','kicad-cli'),'pcb','drc','--format','json',
                        '--all-track-errors','-o','test.json',path.name],check=True,cwd=work)
        result = json.loads((work/'test.json').read_text(encoding='utf8'))
        violations = result['violations']+result['unconnected_items']
        print(factor,n,Counter(v['type'] for v in violations))
        if factor==1:
            assert not violations
        data.append([factor,n,'count',len(violations),''])
        for v in violations:
            data.append([factor,n,v['type'],v['description'],' | '.join(
                f"{item['description']} {item.get('pos','')}" for item in v['items'])])
    with (out/'clearance.csv').open('w',newline='',encoding='utf8') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['scale','tracks','type','detail','items'])
        w.writerows(data)
