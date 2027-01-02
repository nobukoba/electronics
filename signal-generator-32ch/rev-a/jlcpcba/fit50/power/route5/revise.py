import pcbnew as p, pathlib,sys
src=pathlib.Path('../route4')
b=p.LoadBoard(str(src/'sg32.kicad_pcb'))
dx=float(sys.argv[1]) if len(sys.argv)>1 else .09
for ref in ['C73','R37']:
    f=b.FindFootprintByReference(ref)
    f.SetPosition(f.GetPosition()+p.VECTOR2I_MM(*(dx,0)))
for t in b.GetTracks():
    for start in [True,False]:
        point=t.GetStart() if start else t.GetEnd()
        x,y=p.ToMM(point)
        if (x,y) in [(102.13,72.0022),(105.1422,68.99)] and t.GetNetname()=='/START':
            if isinstance(t,p.PCB_VIA):
                if start:t.SetPosition(p.VECTOR2I(point.x+35000,point.y))
            else:(t.SetStart if start else t.SetEnd)(p.VECTOR2I(point.x+35000,point.y))
        if x==101.14 and 67<=y<74 and t.GetNetname()!='/GND':
            (t.SetStart if start else t.SetEnd)(p.VECTOR2I_MM(*(x+dx,y)))
        if x==101.74 and y==70.9522:
            (t.SetStart if start else t.SetEnd)(p.VECTOR2I_MM(*(x,y-dx)))
for f in b.GetFootprints():
    ref=f.GetReference()
    if ref.startswith('TP'):
        for pad in f.Pads():pad.SetLocalSolderMaskMargin(25000)
lib='SG32.pretty/TP1mm_SG32.kicad_mod'
data=(src/lib).read_text()
assert data.count('(size 1 1)')>=1
pathlib.Path(lib).write_text(data.replace('(layers "F.Cu" "F.Mask")','(layers "F.Cu" "F.Mask")\n\t\t(solder_mask_margin 0.025)'))
# Keep the original copper and paste. Use shorter passive body marks in a local library.
import re
old='Capacitor_SMD:C_0603_1608Metric'
new='SG32:C0603_short'
for name in ['SG32.kicad_sym','sg32.kicad_sch','BOM-without-J1.csv']:
    pathlib.Path(name).write_bytes((src/name).read_bytes().replace(old.encode(),new.encode()))
orig=pathlib.Path(sys.executable).parent.parent/'share/kicad/footprints/Capacitor_SMD.pretty/C_0603_1608Metric.kicad_mod'
s=orig.read_text().replace('0.14058','0.055').replace('0.51)','0.415)').replace('"C_0603_1608Metric"','"C0603_short"')
pathlib.Path('SG32.pretty/C0603_short.kicad_mod').write_text(s)
for f in b.GetFootprints():
    if f.GetFPID().GetLibItemName()=='C_0603_1608Metric':
        f.SetFPID(p.LIB_ID('SG32','C0603_short'))
        for g in f.GraphicalItems():
            if g.GetLayer()!=p.F_SilkS:continue
            for get,setter in [(g.GetStart,g.SetStart),(g.GetEnd,g.SetEnd)]:
                a=get()-f.GetPosition()
                def scale(x):
                    return (1 if x>0 else -1)*{140580:55000,510000:415000}[abs(x)]
                setter(f.GetPosition()+p.VECTOR2I(scale(a.x),scale(a.y)))
    if f.GetReference().startswith('TP'):
        for g in f.GraphicalItems():
            if g.GetLayer()==p.F_SilkS:g.SetEnd(g.GetStart()+p.VECTOR2I(795000,0))
pathlib.Path(lib).write_text(pathlib.Path(lib).read_text().replace('0.78 0)','0.795 0)'))
for g in b.GetDrawings():
    if isinstance(g,p.PCB_TEXT) and g.GetText()=='CTR +':g.Move(p.VECTOR2I(0,-35000))
p.SaveBoard('sg32.kicad_pcb',b)
s=(src/'CPL-FIT50.csv').read_bytes()
assert s.count(b',1.14,')==2
pathlib.Path('CPL-FIT50.csv').write_bytes(s.replace(b',1.14,',f',{1.14+dx:.3f},'.encode()))
