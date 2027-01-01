# KiCad 10 Python, after jlc_cpl.py. Test manufacturing constraints by feature type.
import pcbnew as k,csv,os
from pathlib import Path
from collections import Counter
os.chdir(Path(__file__).resolve().parents[1])
b=k.LoadBoard(str(Path('pcb/sg32.kicad_pcb').resolve()))
count=Counter()
for t in b.GetTracks():
    if isinstance(t,k.PCB_VIA):
        d=t.GetDrillValue()
        assert d>=200000 and t.GetWidth(k.F_Cu)-d>=150000
        count['via']+=1
    else:assert t.GetWidth()>=100000
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute()==k.PAD_ATTRIB_NPTH:
            count['npth']+=1
            assert min(p.GetDrillSize())>=500000
        elif p.GetAttribute()==k.PAD_ATTRIB_PTH:
            w,h=sorted(p.GetDrillSize())
            a,c=sorted(p.GetSize())
            assert min(a-w,c-h)>=400000,(f.GetReference(),p.GetNumber(),a,c,w,h)
            if w!=h:
                assert w>=500000 and h>=2*w
                count['slots']+=1
            count['pth']+=1
assert count==dict(via=394,npth=8,pth=75,slots=7),count
print(count)
cpl={r['Designator']:r for r in csv.DictReader(open('assembly/CPL-JLC-DRAFT.csv'))}
for ref,rot,xy in [('U6',270,(9.8625,44.05)),('Y1',180,(63.1,31.15))]:
    f=b.FindFootprintByReference(ref)
    r=cpl[ref]
    assert r['Layer']=='Top' and int(r['Rotation'])==rot
    origin=b.GetDesignSettings().GetAuxOrigin()
    pos=f.GetPosition()-origin
    assert (pos.x,-pos.y)==(float(r['Mid X'])*1e6,float(r['Mid Y'])*1e6)
    pos=f.FindPadByNumber('1').GetPosition()-origin
    assert abs(pos.x/1e6-xy[0])<1e-5 and abs(72+pos.y/1e6-xy[1])<1e-5
    print(ref,'pin 1 top-left coordinates mm',xy,'JLC rotation',rot)

# KEL 8831E, 68-contact top view. Coordinates in nm from lower left.
j=b.FindFootprintByReference('J1')
assert j.GetValue()=='8831E-068-170L-F' and j.GetLayer()==k.F_Cu
assert j.GetOrientationDegrees()==0
pins=set()
for x0 in range(17):
    for row,first in enumerate((1,3,2,4)):
        pin=first+4*x0
        pad=j.FindPadByNumber(str(pin))
        v=pad.GetPosition()-origin
        assert (v.x,-v.y)==(65955000-2540000*x0-1270000*(row%2),10310000-row*1905000),pin
        assert tuple(pad.GetDrillSize())==(900000,900000)
        if pin<=4:assert pad.GetNetname()=='/GND'
        pins.add(pin)
assert len(pins)==68
assert 'J1' not in cpl
cpl_ref={r['Designator']:r for r in csv.DictReader(open('assembly/CPL-A-DRAFT.csv'))}
assert (float(cpl_ref['J1']['Mid X']),float(cpl_ref['J1']['Mid Y']),int(cpl_ref['J1']['Rotation']))==(45,6.5,0)
print('KEL J1 pads OK, hand fit only.')

# Component-side assembly aid, generated from the checked board.
art = ["""<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="444" viewBox="0 0 1100 444">
<rect width="1100" height="444" fill="#f6f8fb"/>
<g font-family="Arial, sans-serif" fill="#153151">
<text x="45" y="42" font-size="24" font-weight="bold">SG32   /   J1    ·    KEL 8831E-068-170L-F</text>
<text x="45" y="72" font-size="17">Component side   ·   FPGA above   ·   Pin 1 upper right, pins 1-4 GND   ·   All 68 contacts soldered</text>
<path d="M45 98 H1055 V346 H45 Z" fill="#105653"/>
<rect x="83.52" y="165" width="932.96" height="145" fill="none" stroke="#e7f9f3" stroke-width="2"/>
<path d="M875.28 133 h20 l-10 15 Z" fill="#ffe085"/>
<text x="885" y="124" font-size="19" text-anchor="middle" fill="#fff">1</text>
<text x="550" y="137" text-anchor="middle" font-size="16" fill="#fff">PCB TOP   /   68 PTH   +   2 NPTH</text>
<path d="M45 346 H1055" stroke="#143637" stroke-width="4"/>
<text x="76" y="375" font-size="16">BOARD EDGE</text>
<path d="M550 318 V387 M539 375 L550 387 L561 375" fill="none" stroke="#e57a29" stroke-width="5"/>
<text x="550" y="421" text-anchor="middle" font-size="19" font-weight="bold">HAND FIT AFTER PCBA   /   CABLE SIDE</text>"""]
for pad in j.Pads():
    v=pad.GetPosition()-origin
    x=550+16*(v.x/1e6-45)
    y=346+16*v.y/1e6
    pin=pad.GetNumber()
    if not pin:
        art.append(f'<circle cx="{x}" cy="{y}" r="18.4" fill="#f6f8fb"/>')
        continue
    if pin=='1':
        art.append(f'<rect x="{x-10.4}" y="{y-10.4}" width="20.8" height="20.8" fill="#ffe085"/>')
    else:
        art.append(f'<circle cx="{x}" cy="{y}" r="10.4" fill="#ecbb6e"/>')
    art.append(f'<text x="{x}" y="{y+4}" text-anchor="middle" font-size="11" font-weight="bold">{pin}</text>')
Path('assembly/J1-top.svg').write_text(''.join(art)+'</g></svg>',encoding='utf8')
