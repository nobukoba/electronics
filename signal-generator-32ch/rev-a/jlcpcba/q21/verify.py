"""KiCad 10 Python. Verify copper and assembly deltas against Q20."""
import pcbnew as k, csv, os
from pathlib import Path
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def tracks(b):
    return Counter((t.GetNetname(), t.GetClass(),tuple(t.GetStart()),tuple(t.GetEnd()),t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth(),t.GetLayer()) for t in b.GetTracks())
a=k.LoadBoard('../q20/sg32.kicad_pcb')
b=k.LoadBoard('sg32.kicad_pcb')
ta,tb=tracks(a),tracks(b)
assert not ta-tb
print('added tracks/vias:',Counter((t[0],t[1]) for t in (tb-ta).elements()))
assert {t[0] for t in tb-ta}=={'/GND','/DAMP','/EXT5'}
def feet(board):return {f.GetReference():(tuple(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue()) for f in board.GetFootprints()}
fa,fb=feet(a),feet(b)
assert fa.items()<=fb.items() and set(fb)-set(fa)=={'C75','C76'}
assert a.GetBoardEdgesBoundingBox()==b.GetBoardEdgesBoundingBox()
print('152 existing footprints unchanged, board outline bounds unchanged, no LVDS changes')
zones=[z for z in b.Zones() if z.GetNetname()=='/GND']
assert len(zones)==3
for t in b.GetTracks():
    if not isinstance(t,k.PCB_VIA) or t.GetNetname()!='/GND':continue
    pt=t.GetPosition()
    if any(tuple(pt)==tuple(v.GetPosition()) for v in a.GetTracks() if isinstance(v,k.PCB_VIA)):continue
    assert all(z.GetFilledPolysList(z.GetLayer()).Contains(pt) for z in zones)
    gap=min((max(p.GetBoundingBox().GetLeft()-pt.x,pt.x-p.GetBoundingBox().GetRight(),0)**2+max(p.GetBoundingBox().GetTop()-pt.y,pt.y-p.GetBoundingBox().GetBottom(),0)**2)**.5/1e6-.205 for p in b.GetPads() if p.IsOnLayer(k.F_Cu))
    print(tuple(pt),'inside all 3 GND fills, via copper to nearest pad mm',gap)
    assert gap>=.12
bom=read('BOM-without-J1.csv')
ids={x:r['LCSC Part #'] for r in bom for x in r['Designator'].split(',')}
cpl=read('CPL-Q21.csv')
assert cpl[:-2]==read('../q20/CPL-Q20.csv')
assert len(ids)==len(cpl)==135 and set(ids)=={r['Designator'] for r in cpl} and len(bom)==38
for r in cpl[-2:]:
    ref=r['Designator']
    (x,y),rot,val=fb[ref]
    assert val=='22u' and ids[ref]=='C307529' and rot%360==float(r['Rotation'])
    assert abs(x/1e6-100-float(r['Mid X']))<1e-5 and abs(132-y/1e6-float(r['Mid Y']))<1e-5
print('38 BOM codes, 135 placements, original transforms preserved, C75/C76 checked')

