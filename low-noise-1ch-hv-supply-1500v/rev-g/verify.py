"""Read-only checks. Run after EM, circuit and bench reports."""
from pathlib import Path
import re,csv,math,xml.etree.ElementTree as ET,json,base64
root=Path(__file__).resolve().parent
def read(f):return (root/f).read_text(encoding='utf8')
def rows(f):return list(csv.DictReader(read(f).splitlines()))
for f in root.rglob('*.svg'): ET.parse(f)
pads=rows('bench/points.csv')
board=read('bench/tp-only.kicad_pcb')
assert len(pads)==15 and board.count('exclude_from_pos_files exclude_from_bom')==15
for r in pads:
    x,y=int(r['x_mm']),int(r['y_mm'])
    assert f'(at {x} {120-y})' in board and f'"{r["ref"]}"' in board
    assert f'"{r["net"]}"' in board
assert all(s in read('bench/drc.rpt') for s in ['0 DRC violations','0 unconnected pads','0 Footprint errors'])
assert len(rows('bench/predicted.csv'))==162
parts=rows('assembly/sourcing.csv')
assert len([r for r in parts if r['route']=='JLC-SMT' and r['house_id'].startswith('C')])==9
for h in (1,2):
    for g in (0,1):
        t=rows(f'em/c{h}-{g}-24.csv')
        assert len(t)==100 and len({tuple(sorted((r['target'],r['other']))) for r in t})==90
        assert all(float(r['relative_residual'])<1e-8 and float(r['mutual_fF'])>=0 for r in t)
s=rows('spice/summary.csv')
assert len(s)==11
for r in s:
    deck=read('spice/'+r['case']+'.cir')
    assert deck.count('Cem')==90 and 'Cx acin' not in deck
    assert len(rows('spice/'+r['case']+'.csv'))==15
    assert all(math.isfinite(float(v)) for k,v in r.items() if k!='case')
    assert (float(r['trip_ms'])>0)==r['case'].startswith(('release','fault'))
    print(r['case'],'HV peak',round(float(r['hv_peak_V']),3),'V | last 2ms', round(float(r['hv_pp2ms_mV']),4),'mVpp')
decay=rows('em/decay.csv')
test=rows('em/passivity.csv')
assert len(decay)==20 and len(test)==32
for h in (2,4):
    for g in (0,1):
        matrix=read(f'em/p{h}-{g}.s5p').splitlines()
        v=list(map(float,' '.join(matrix[2:]).split()))
        assert len(v)==51*8 and all(math.isfinite(a) for a in v)
        assert v[::51]==[x*1e6 for x in (10,20,50,100,200,300,400,500)]
assert len(rows('em/coupling.csv'))==32
raw=json.loads(re.search(r'const raw=(.*?), heights=',read('em/fields.html')).group(1))
assert len(raw)==5 and all(len(base64.b64decode(a))==2*6*81*61 for a in raw.values())
print('EM reached -60 dB',sum(int(r['reached_minus60dB']) for r in decay),'/20')
print('Passive samples',sum(int(r['passive']) for r in test),'/32')
print('Largest reciprocity error',max(float(r['max_reciprocity_error']) for r in test))
assert all(int(r['reached_minus60dB']) for r in decay)
assert all(int(r['passive']) for r in test)
print('File and numerical checks passed. No hardware qualification.')
