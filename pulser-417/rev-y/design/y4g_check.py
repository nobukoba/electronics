"""Compare Y4G and Y4 artifacts after KiCad 10 DRC, ERC and pad parity."""
from pathlib import Path
import csv,re,collections
base=Path(__file__).resolve().parents[1]/'timing/Y4'
old,new=base/'board',base/'gnd'
a,b=[(d/'pulser-417.kicad_pcb').read_text('utf8') for d in (old,new)]
a=a.replace('"SHIELD"','"GND"')
assert 'SHIELD' not in b and 'SHIELD' not in (new/'pulser-417.kicad_sch').read_text('utf8')
def sections(s,kind):
    return re.findall(r'^\t\('+kind+r'\b.*?^\t\)$',s,re.M|re.S)
for k in ['segment','via']:
    def tracks(s):
        return collections.Counter(re.sub(r'\(uuid .*?\)','',t) for t in sections(s,k))
    extra=tracks(b)-tracks(a)
    assert tracks(a) and not tracks(a)-tracks(b)
    assert sum(extra.values())==(1 if k=='segment' else 0)
    if extra:
        stub=next(iter(extra))
        assert all(t in stub for t in ['(net "BASE")','(start 115.56 90.82)','(end 115.88 90.5)','(width 0.22)'])
    print(k,len(sections(a,k)))
def pads(s):
    out={}
    for f in sections(s,'footprint'):
        ref=re.search(r'"Reference" "([^"]+)"',f)[1]
        nets=tuple(re.findall(r'\(net "([^"]+)"\)',f))
        if nets:
            out[ref]=(re.search(r'\(at ([^)]+)\)',f)[1],nets)
    return out
p,q=pads(a),pads(b)
assert len(p)>40 and q==dict(p,TP10=('116.15 95.98',('GND',)),TP11=('115.85 100.46',('VIN',)),TP12=('115.88 90.5',('BASE',)))
assert q['Q1'][1][0]=='BASE' and q['U5'][1][2]=='VIN'
assert q['TP3'][1]==q['TP10'][1]==('GND',) and q['TP2'][1]==('VEE',)
with (new/'probes.csv').open() as f:
    rows=list(csv.reader(f))[1:]
assert len(rows)==12
for ref,net,x,y,d in rows:
    u,v=map(float,q[ref][0].split())
    assert abs(130.55-u-float(x))<1e-5 and abs(v-80-float(y))<1e-5
    f,=[s for s in sections(b,'footprint') if '"Reference" "'+ref+'"' in s]
    assert '(layers "B.Cu" "B.Mask")' in f and q[ref][1]==(net,)
    assert float(re.search(r'\(pad "1".*?\(size ([\d.]+)',f,re.S)[1])==float(d)
for tail in ['SMA-BOM.csv','SMA-CPL.csv']:
    assert (old/('Y4-'+tail)).read_bytes()==(new/('Y4G-'+tail)).read_bytes()
print('PASS: one added BASE stub, unchanged placements, connectivity, BOM/CPL. 12 probe pads.')
