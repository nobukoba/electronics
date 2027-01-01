"""Collect simulation outputs and generate comparison plot."""
from pathlib import Path
import csv,math
p=Path(__file__).resolve().parent
def read(n):
    with (p/(n+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def combine(names,filename):
    data={}
    for n in names:
        r,=read(n)
        assert n==r['case'] and all(math.isfinite(float(v)) for k,v in r.items() if k!='case')
        assert (p/(n+'.cir')).read_text().count('Cem')==90
        data[n]=r
    with (p/filename).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n');w.writeheader();w.writerows(data.values())
    return data
cases=read('cases')
data=combine([c['case'] for c in cases],'summary.csv')
held=combine(['Ghold','H2hold','H4hold','H2iso','H4iso'],'release.csv')
for n,key in zip(['Ghold','H2hold','H4hold'],['sine','two','four']):
    assert abs(float(held[n]['mVpp'])-float(data[key]['HV_mVpp']))<.01
for c in cases:
    r=data[c['case']]
    if c['kind'] in ['open','broken']:assert float(r['trip_ms'])>3
    else:assert float(r['trip_ms'])==-1
    print(r['case'],*[round(float(r[k]),4) for k in ['HV_V','HV_mVpp','peak_V','Ip_rms_A']])
print('settled trials',len(held))
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 535"><rect width="990" height="535" fill="#f5f8fc"/>']
def label(x,y,t,size=16,c='#16334a'):
    s.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,sans-serif" font-weight="600" font-size="{size}">{t}</text>')
label(32,44,'HV 01    /    100 kHz DRIVE COMPARISON',25)
label(32,74,'Output variation in mVpp    •    final 2 ms of 105 ms    •    1.5 MΩ load    •    40 ns max step',16)
width=54
for y,txt,keys in [(145,'Nominal',['sine','two','four']),(293,'+20 fF',[None,'two20f','four20f']),(441,'+100 fF',['sineStray','twoStray','fourStray'])]:
    label(32,y,txt,18)
    for j,n in enumerate(keys):
        Y=y+32*j-29
        label(150,Y+16,['Rev G','2 poles','4 poles'][j],15)
        if not n:label(242,Y+16,'Not simulated',14,'#65788a');continue
        v=float(data[n]['HV_mVpp']);col=['#697e99','#087e7b','#264c80'][j]
        s.append(f'<rect x="236" y="{Y}" width="{width*v}" height="20" rx="3" fill="{col}"/>')
        label(244+width*v,Y+16,f'{v:.2f}',15,col)
x=236+width*5
s.append(f'<path d="M{x} 105 V508" stroke="#c9522a" stroke-width="2" stroke-dasharray="5 4"/>')
label(x+7,107,'5 mVpp target',14,'#a74122')
s.append('</svg>')
(p/'comparison.svg').write_text(''.join(s),encoding='utf8')
