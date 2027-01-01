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
assert count==dict(via=384,npth=8,pth=75,slots=7),count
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
