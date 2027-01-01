import csv,sys,math
from pathlib import Path
p=Path(__file__).resolve().parent
def table(n):return list(csv.DictReader((p/(n+'.csv')).read_text().splitlines()))
tests={}
for f in sorted(p.glob('*.csv')):
    if f.stem=='summary' or f.stem.endswith('-trace'):continue
    tests[f.stem]={row['node']:row for row in table(f.stem)}
for name,vals in tests.items():
    assert len(vals)==15
    if name.endswith('_F2') and float(vals['hv']['trip_ms'])>0:assert float(vals['kill']['mean100us'])>.99
    for r in vals.values():assert all(math.isfinite(float(z)) for z in list(r.values())[2:])
with (p/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('case duration_ms maxstep_ns hv_mean100us_V hv_peak_V hv_pp100us_mV hv_pp2ms_mV mon_mean100us_V ov_pp2ms_mV trip_ms kill_mean100us'.split())
    for n,v in tests.items():
        h=v['hv']
        w.writerow([n,h['duration_ms'],h['maxstep_ns'],h['mean100us'],h['max'],float(h['pp100us'])*1e3,float(h['pp2ms'])*1e3,v['mon']['mean100us'],float(v['ov']['pp2ms'])*1e3,h['trip_ms'],v['kill']['mean100us']])
print(len(tests),'cases')
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 620"><rect width="1160" height="620" fill="#f4f7fa"/>']
teal,navy,orange='#006e63','#17354d','#be4c25'
def label(x,y,t,size=16,color=navy,a='start'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Arial,sans-serif" font-weight="600" font-size="{size}" fill="{color}">{t}</text>')
def line(x,y,X,Y):s.append(f'<path d="M{x} {y}L{X} {Y}" stroke="#c4d3db" fill="none"/>')
label(38,47,'HV 01    /    LAST FOUR SWITCHING CYCLES',25)
label(1120,47,'REV F2    •    1 mm extraction    /    40 ns',17,teal,'end')
label(38,81,'DC mean removed for each trace. Independent vertical scales.',16)
label(800,81,'No screen',17,orange);label(956,81,'Grounded screen',17,teal)
for j,(key,unit,limit) in enumerate([('hv_V','HV OUT',.8),('mon_V','MON',1.6),('ov_V','OV sense',9)]):
    y=180+155*j
    for v in (-1,0,1):
        line(175,y+v*64,1115,y+v*64)
        label(161,y+v*64+5,f'{-v*limit:g}',14,navy,'end')
    label(33,y-4,unit);label(33,y+17,'mV',14)
    for n,color in [('free_F2',orange),('dense_F2',teal)]:
        rows=table(n+'-trace');t=[float(r['t_us']) for r in rows];v=[float(r[key]) for r in rows]
        avg=sum(v)/len(v)
        path=' '.join(f'{1115+23.5*a:.2f},{y-(b-avg)*64000/limit:.2f}' for a,b in zip(t,v))
        s.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.1"/>')
for t in range(-40,1,10):
    x=1115+t*23.5
    label(x,580,str(t),15,navy,'middle')
label(645,605,'Time before end of run (µs)',15,navy,'middle')
(p/'waves.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
