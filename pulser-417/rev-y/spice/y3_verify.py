from pathlib import Path
import csv
d=Path(__file__).resolve().parents[1]/'timing/Y3'
def read(name,n):
    with (d/(name+'.csv')).open() as f:a=list(csv.DictReader(f))
    assert len(a)==n,(name,len(a))
    return a
rows=[]
def group(name,a):
    def values(k):return [float(r[k]) for r in a]
    noise=sum(sum(int(r.get(k,0)) for k in ('fail025','fail050','fail100')) for r in a) if 'fail025' in a[0] else ''
    rows.append([name,len(a),min(values('peak_mV')),max(values('peak_mV')),min(values('width_ns')),max(values('width_ns')),max(values('pos_mV')),min(values('low_mV')),sum(v < -5 for v in values('low_mV')),sum(v!=1 for v in values('hits')),sum(v!=1 for v in values('drives')),max(values('tail')),sum(v>2 for v in values('tail')),max(values('late')),noise])
for f,n in [('grid0.2',120),('grid0.25',26),('gridrelief',120),('0.2-15',124),('relief-15',124)]:
    a=read(f,n)
    b=a[:103]
    assert all(r['pF']=='5' and r['cell']=='3' for r in b)
    group(f,b)
    group(f+' 3m',[r for r in b if r['length']=='3'])
    group(f+' nominal',[r for r in b if r['idx'] in ('9','45')])
    if n>103:group(f+' 10pF',[r for r in a[103:] if r['pF']=='10'])
for f,n in [('joint18',64),('alt18',44),('joint15',64),('cap15',48),('time15',6),('limits',48),('limits11',48),('limits15',48),('fab',42),('fab15',42),('extra',57),('extra15',51)]:
    a=read(f,n)
    if f=='cap15':
        group('cap15 10pF',a)
        continue
    for cap in sorted({r.get('pF','5') for r in a}):group(f+' '+cap+'pF',[r for r in a if r.get('pF','5')==cap])
for p in ['','R13-15/']:
    a=read(p+'assembly',34)
    assert all(r['sufficient']=='True' and r['checked_code']==r['proposed_code'] for r in a)
    assert sum(r['assembly']=='manualWeld' for r in a)==1
with (d/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('dataset n minPeak maxPeak minWidth maxWidth maxPositive minAfter fail5 failHits failDrives maxTail failTail maxLate noiseFailures'.split())
    w.writerows(rows)

# Keep timing and power runs separate from the single-shot population.
for key in ('train15','retry10','retry15'):
    a=read(key,6)
    for t in (0,25,70):
        pair=[r for r in a if int(r['temp'])==t]
        assert len(pair)==2 and all(r['hits']=='1' for r in pair)
        assert 100 < float(pair[1]['clk_us'])-float(pair[0]['clk_us']) < 110
for key in ('rail2.456','rail2.25'):
    assert read(key,1)[0]['hits']=='1'
assert all(r['hits']=='1' for r in read('window15',5) if r['rail_V']=='2.5')
for key,n in [('verify-power',4),('power15',4),('pfast',2)]:
    for r in read(key,n):
        if r['mode']=='verify':
            assert int(r['clk_window'])>0 and r['clk_window']==r['crossings_window']
        else:
            assert r['mode']=='rise' and int(r['crossings'])>=1 # known startup issue
