"""Relate abstract control logic and low-voltage pads to ngspice values."""
from pathlib import Path
import csv,bisect,sys
p=Path(__file__).parent
prev=p.parents[1]/'rev-e'
sys.path.insert(0,str(prev))
from engine import run,vector
pads=list(csv.DictReader((p/'points.csv').read_text(encoding='utf8').splitlines()))
assert len(pads)==15
out=[]
for level,contract in [(5,0),(15,0),(15,1),(20,1)]:
    run((prev/'pd.cir').read_text().replace('level=15 contract=1',f'level={level} contract={contract}'))
    t=vector('time')
    for ms in [1,10,25,31,59,64]:
        i=bisect.bisect_left(t,ms*.001)
        assert bool(vector('en')[i]>.5)==bool(level==15 and contract and ms in (25,64))
        for r in pads:
            if r['model']!='pd':continue
            v=vector(r['node'])[i]
            if r['net']=='PD_OK_N':v=1-v
            out.append([f'pd{level}-contract{contract}',ms,r['ref'],r['net'],round(v,7),'V' if r['node'] in ('port','bus') else 'logic'])
for name in ('start_F2','release_F2','fault_F2','meter_F2','dense_F2','aux_F2'):
    table={r['node']:r for r in csv.DictReader((p.parent/'spice'/(name+'.csv')).read_text().splitlines())}
    for r in pads:
        if r['model'] not in ('bridge','aux'):continue
        # Ebuf is an ideal unity-gain source in Rev E2.
        node='fb' if r['node']=='buf' else r['node']
        value=float(table[node]['mean100us'])
        out.append([name,table[node]['duration_ms'],r['ref'],r['net'],round(value,8),'logic' if node=='kill' else 'V'])
with (p/'predicted.csv').open('w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow(['simulation','sample_or_window_end_ms','testpoint','net','model_value','unit'])
    w.writerows(out)
with (p/'record.csv').open('w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow('board_rev serial date operator supply load cable probe input_impedance bandwidth point reference value unit uncertainty result notes'.split())
    for r in pads:w.writerow(['']*10+[r['ref'],r['reference']]+['']*5)
    w.writerow(['']*10+['HV_OUT','HV_RETURN','','mVpp','','','External guarded measurement only'])
