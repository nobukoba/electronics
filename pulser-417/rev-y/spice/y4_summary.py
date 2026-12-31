import csv
from pathlib import Path
d=Path(__file__).resolve().parents[1]/'timing/Y4/board'
def read(file,n):
    with (d/(file+'.csv')).open() as f:
        a=list(csv.DictReader(f))
    assert len(a)==n,(file,n,len(a))
    return a
def group(name,a):
    v=lambda k:[float(x[k]) for x in a]
    noise=sum(sum(int(r.get(k,0)) for k in ('fail025','fail050','fail100')) for r in a) if 'fail025' in a[0] else ''
    result.append([name,len(a),min(v('peak_mV')),max(v('peak_mV')),min(v('width_ns')),max(v('width_ns')),max(v('pos_mV')),min(v('low_mV')),sum(x<-5 for x in v('low_mV')),sum(x!=1 for x in v('hits')),sum(x!=1 for x in v('drives')),max(v('tail')),sum(x>2 for x in v('tail')),max(v('late')),noise])
result=[]
for f,n in [('grid0.2',128),('grid0.25',128),('local0.2',124),('local0.25',124),('gridwide',21),('gridthin',21),('stress',104),('joint',64)]:
    a=read(f,n)
    if n>120:
        assert [int(x['idx']) for x in a[:103]]==list(range(103))
        group(f+' 3m5p',[r for r in a if r['length']=='3' and r['pF']=='5'])
        group(f+' nom',[r for r in a if r['idx'] in ('9','45') and r['pF']=='5'])
    for cap in sorted({r['pF'] for r in a}):group(f+' '+cap+'p',[r for r in a if r['pF']==cap])
group('rail',read('rail',30))
group('trim',read('trim',64))
for f,n in [('stop_checked',19),('monitor',36),('trim',64),('assembly',36),('edges',36)]:read(f,n)
with (d/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('dataset n minPeak maxPeak minWidth maxWidth maxPositive minAfter fail5 failHits failDrives maxTail failTail maxLate noiseFailures'.split())
    w.writerows(result)
