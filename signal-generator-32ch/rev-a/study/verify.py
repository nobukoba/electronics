from pathlib import Path
import csv,zipfile,re,hashlib
root=Path(__file__).resolve().parent
def table(name):
    return list(csv.DictReader((root/name).open()))
# Verify the study geometry against the original version, then check current artifacts.
for l in (root.parent/'jlcpcba/SG32-RevA-QUOTE-02.sha256').read_text().splitlines():
    h,f=l.split()
    if f=='pcb/geometry.json' or f.endswith('.zip'):
        assert hashlib.sha256((root.parent/f).read_bytes()).hexdigest()==h
for l in (root.parent/'jlcpcba/SG32-RevA-QUOTE-11.sha256').read_text().splitlines():
    h,f=l.split()
    assert hashlib.sha256((root.parent/f).read_bytes()).hexdigest()==h
assert len(table('sweep.csv'))==22 and all(int(r['pass'])==32 for r in table('sweep.csv') if r['gap_ns']=='2')
assert len(table('edge.csv'))==88 and len(table('bga.csv'))==16
assert all(float(r['remaining_low_mV'])>0 and float(r['remaining_high_mV'])>0 for r in table('headroom.csv') if float(r['tol_pct'])==.1)
with zipfile.ZipFile(root/'evidence.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for path in sorted((root/'work').glob('*/*')):
        if path.name not in ['model.xml','solver.log','rail.cir','bank.cir','ng.log'] and not re.fullmatch('port_[ui]t_[1-8]',path.name):continue
        s=path.read_text(encoding='utf-8-sig')
        assert not re.search(r'(?i)[A-Z]:[\\/]|kobayash|/Users/',s),path
        z.writestr(path.relative_to(root/'work').as_posix(),s)
    for model in [6,15]:
        rpt=(root.parents[1]/f'spartan7/work/ila-xc7s{model}ftgb196-2/power.rpt').read_text()
        z.writestr(f'power-{model}.txt','\n'.join(l for l in rpt.splitlines() if re.match(r'^\| (Device +:|Design State|Total On-Chip Power|Confidence Level |Vccint |Vccaux |Vccbram |Vcco25 )',l)))
with zipfile.ZipFile(root/'evidence.zip') as z:
    assert not z.testzip() and len(z.namelist())==97,len(z.namelist())
    print(z.read('power-6.txt').decode()[:400])
