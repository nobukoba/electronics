"""Read saved KiCad board and walk each output from its source pad to J1."""
import pcbnew as k,csv,os,json,math
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
b=k.LoadBoard(str(Path('sg32.kicad_pcb').resolve()))
def xy(v):return (round(k.ToMM(v.x)-100,6),round(k.ToMM(v.y)-60,6))
def walk(name):
    pads={f.GetReference():p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==name}
    assert set(pads)=={'U1','J1'}
    pos=xy(pads['U1'].GetPosition());layer=k.F_Cu
    pool=[t for t in b.GetTracks() if t.GetNetname()==name];parts=[]
    while pool:
        match=[t for t in pool if (isinstance(t,k.PCB_VIA) or t.GetLayer()==layer) and pos in [xy(t.GetStart()),xy(t.GetEnd())]]
        assert len(match)==1,(name,pos,len(match))
        t=match[0];pool.remove(t)
        if isinstance(t,k.PCB_VIA):
            assert layer==k.F_Cu and t.GetViaType()==k.VIATYPE_THROUGH
            layer=next(r.GetLayer() for r in pool if pos in [xy(r.GetStart()),xy(r.GetEnd())])
            parts.append(['via',pos,pos,k.ToMM(t.GetWidth(k.F_Cu)),k.ToMM(t.GetDrillValue())])
        else:
            end=xy(t.GetEnd()) if xy(t.GetStart())==pos else xy(t.GetStart())
            parts.append([b.GetLayerName(layer),pos,end,k.ToMM(t.GetWidth()),math.dist(pos,end)])
            pos=end
    assert pos==xy(pads['J1'].GetPosition()) and sum(t[0]=='via' for t in parts)==1
    return parts,pads['U1'].GetNumber(),pads['J1'].GetNumber()
data={};rows=[]
for ch in range(32):
    vals=[]
    for pn in 'PN':
        name=f'CH{ch:02}_{pn}'
        parts,ball,pin=walk('/'+name)
        data[name]=parts
        lengths=[sum(t[-1] for t in parts if t[0]==la) for la in ['F.Cu','In3.Cu','B.Cu']]
        vals.append(sum(lengths))
        rows.append([ch,pn,ball,pin,*[round(v,5) for v in lengths],1,round(sum(lengths),5)])
    for row in rows[-2:]:row.append(round(vals[1]-vals[0],5))
with open('lengths.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('ch leg ball J1 F_mm In3_mm B_mm vias planar_mm N_minus_P_mm'.split());w.writerows(rows)
Path('geometry.json').write_text(json.dumps(data))
print('64 continuous routes. N - P (mm)',[round(r[-1],2) for r in rows[::2]])

xdc=Path('../../../spartan7/sg32.xdc').read_text()
for ch,leg,ball,pin,*_ in rows:
    assert int(pin)==ch*2+(5 if leg=='P' else 6)
    assert f'PACKAGE_PIN {ball} IOSTANDARD LVDS_25}} [get_ports {{out_{leg.lower()}[{ch}]}}]' in xdc
assert all(abs(r[-1])<.001 for r in rows)
assert not any('/CH' in line for line in Path('drc.txt').read_text(encoding='utf8').splitlines())
print('PASS XDC / board / provisional J1 mapping')

zones=[z for z in b.Zones() if z.GetNetname()=='/GND']
vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
assert len(zones)==3 and len(vias)==400
assert all(v.GetDrillValue()==300000 and v.GetWidth(k.F_Cu)==510000 for v in vias)
g=[v for v in vias if v.GetNetname()=='/GND']
assert all(z.GetFilledPolysList(z.GetLayer()).Contains(v.GetPosition()) for z in zones for v in g)
print(len(g),'GND vias, all connected to three planes')
def feet(board):return {f.GetReference():(tuple(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue()) for f in board.GetFootprints()}
assert feet(b)==feet(k.LoadBoard('../q21/sg32.kicad_pcb'))
print('Q21 footprint positions and values preserved')
