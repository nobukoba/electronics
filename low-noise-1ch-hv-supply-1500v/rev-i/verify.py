from pathlib import Path
import csv,math
p=Path(__file__).resolve().parent
def rows(name):
    with (p/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def read(name,num):
    r=rows(name)
    assert len(r)==num
    for x in r:
        assert all(math.isfinite(float(v)) for k,v in x.items() if k!='case' and v!='')
        if name in ('check','longrun','detail','corners'):
            net=(p/(x['case']+'.cir')).read_text()
            assert 'Vhold' not in net and net.count('Cem')==90 and 'Bhold' in net
    return {x['case']:x for x in r}
read('corners',4)
s=read('sweep',12)
v=read('range',18)
c=read('check',8)
d=read('detail',7)
l=read('longrun',4)
assert all(float(r['surplus_mA'])<0 for r in s.values() if int(r['turns'])==14)
assert float(c['release']['trip_ms'])>8 and float(d['leak']['maxkill'])>.5
for key in ('steady','steadyFine','steady20f'):
    x=l[key]
    assert float(x['trip_ms'])<0
    print(key,x['HV_V'],x['ripple_mVpp'],x['USB_A'])
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 494"><rect width="1060" height="494" fill="#f1f6f8"/>']
def line(x,y,X,Y,color='#bfd1d9',w=1):
    svg.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{color}" stroke-width="{w}"/>')
def txt(x,y,t,size=15,c='#143750'):
    svg.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{c}" font-weight="600">{t}</text>')
txt(32,38,'HV 01   /   5 V INPUT    •    PHASE-SHIFT BRIDGE',24)
txt(34,80,'Surplus at a forced 1,500 V   /   mA',18)
txt(554,80,'HV variation over the last 2 ms   /   mVpp',18)
for x in [110,120,130,140,145]:
    a=87+11*(x-110)
    line(a,126,a,403);txt(a-12,426,x)
for y in [-1,-.5,0,.5,1,1.5,2]:
    b=306-88*y;line(87,b,472,b,'#143750' if y==0 else '#bfd1d9');txt(35,b+5,y)
colors=['#296393','#047963','#bf591c']
for j,V in enumerate([4.75,5,5.25]):
    data=[(87+11*(float(r['phase_deg'])-110),306-88*float(r['surplus_mA'])) for r in v.values() if float(r['source_V'])==V]
    txt(95+120*j,110,f'{V} V',15,colors[j])
    for (x,y),(a,b) in zip(data,data[1:]):line(x,y,a,b,colors[j],2)
    for x,y in data:svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{colors[j]}"/>')
txt(87,464,'Phase shift (degrees)  /  7 : 420 turns')
rr=[(c['nom'],'12 ms  /  40 ns'),(c['fine'],'12 ms  /  20 ns'),(l['steady'],'32 ms  /  40 ns'),(l['steadyFine'],'32 ms  /  20 ns'),(l['steady20f'],'32 ms  /  +20 fF')]
scale=255/max(6,max(float(r['ripple_mVpp']) for r,t in rr))
for j,(r,t) in enumerate(rr):
    U=float(r['ripple_mVpp']);b=150+j*56
    txt(554,b+6,t);line(704,b,704+scale*U,b,colors[1 if U<=5 else 2],20)
    txt(712+scale*U,b+6,f'{U:.2f}')
line(704+scale*5,116,704+scale*5,407,'#ad5032',1.5)
txt(704+scale*5-6,427,'5')
txt(554,464,'Fixed 124.5 degrees  /  5 V  /  precharged')
(p/'results.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')
print('53 cases checked')
