"""Build the J1-only configuration without touching the shared PCB or BOM."""
from pathlib import Path
import shutil,tempfile,csv,zipfile,re
from collections import Counter
import parts as src
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

def model(path):
    # Local origin is pad centroid. Z positive points away from B.Cu.
    # 1.70 slot, 1.60 PCB. Approximate pin heights; KiCad STEP uses outer copper datums.
    x=-2.3
    z=.475
    def cylinder(a,b,r):
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x+a,0,z),gp_Dir(1,0,0)),r,b-a).Shape()
    def box(a,y,h,l,w,t):
        return BRepPrimAPI_MakeBox(gp_Pnt(x+a,y,h),l,w,t).Shape()
    def ring(a,b,r,h):
        return BRepAlgoAPI_Cut(cylinder(a,b,r),cylinder(a-.01,b+.01,h)).Shape()
    # Simplified thread crests, centre socket recess and mounting tabs.
    s=[box(-1.5,-3.25,z-3.25,1.5,6.5,6.5),ring(-9.5,-1.5,2.68,2.28),
       ring(-7.6,-1.5,2.28,.55),ring(-7.55,-1.5,.55,.28),cylinder(0,4,.475)]
    for i in range(6):
        a=-8.46+i*.7056
        s.append(ring(a,a+.42,3.125,2.68))
    for y in (-2.55,2.55):
        for h in (.025,-2.575):
            s.append(box(0,y-.45,h,4,.9,.9))
    wr=STEPControl_Writer()
    for ob in s:assert wr.Transfer(ob,STEPControl_AsIs)==IFSelect_RetDone
    assert wr.Write(str(path))==IFSelect_RetDone

def holder(path):
    # Simplified, empty clip. Only for indicating placement and polarity.
    wr=STEPControl_Writer()
    def plate(x,y,z,w,d,h):
        a=BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape()
        assert wr.Transfer(a,STEPControl_AsIs)==IFSelect_RetDone
    plate(-8,-10.3,3.9,16,20.6,.3)
    for side in (-1,1):
        plate(-7.8,10 if side==1 else -10.3,.25,15.6,.3,3.65)
        plate(-2.65,10.1 if side==1 else -11.6,0,5.3,1.5,.25)
    assert wr.Write(str(path))==IFSelect_RetDone

base=src.ROOT
out=base/'sma'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    src.SMA_BUILD=True
    src.ROOT=root
    src.PCB=root/'pcb'
    src.SCH=root/'schematics'
    for p in (src.PCB/'PP417.pretty',src.SCH,root/'assembly',root/'docs',root/'gerber',root/'check'):
        p.mkdir(parents=True,exist_ok=True)
    model(src.PCB/'J1.step')
    holder(src.PCB/'BT1.step')
    import schematic,board,verify
    pcb=src.PCB/'pulser-417.kicad_pcb'
    verify.cli('pcb','drc','--refill-zones','--save-board','--exit-code-violations','-o',root/'pcb.rpt',pcb)
    verify.build(root/'check')
    with (root/'assembly/CPL-C.csv').open() as f: cpl=list(csv.DictReader(f))
    with (root/'assembly/BOM-C.csv').open() as f: bom=list(csv.DictReader(f))
    assert len(cpl)==19 and len(bom)==12
    assert [r['LCSC Part #'] for r in bom if r['Designator']=='J1']==['C496550']
    assert [r for r in cpl if r['Designator']=='J1']==[dict(zip(cpl[0],['J1','2.300','12.400','Bottom','0']))]
    # Compare generated KiCad geometry before reusing the original fabrication ZIP.
    # Ignore random object UUIDs and order, not pad positions or net assignments.
    def geometry(file):
        src=file.read_text(encoding='utf8')
        def clean(t):return re.sub(r'\(uuid "[^"]+"\)','',t)
        groups=Counter()
        for kind in ('segment','via','zone','gr_rect','gr_text','footprint'):
            for block in re.findall(r'(?ms)^\t\('+kind+r'\b.*?^\t\)',src):
                if kind=='footprint':
                    tag=block.split('\n')[0]
                    origin=re.search(r'(?m)^\t\t\(at [^)]*\)',block)[0]
                    layer=re.search(r'(?m)^\t\t\(layer [^)]*\)',block)[0]
                    pads=sorted(clean(t) for t in re.findall(r'(?ms)^\t\t\(pad .*?^\t\t\)',block))
                    assert pads
                    block=str((tag,origin,layer,pads))
                groups[(kind,clean(block))]+=1
        assert {key[0] for key in groups}=={'segment','via','zone','gr_rect','gr_text','footprint'}
        return groups
    assert geometry(base/'pcb/pulser-417.kicad_pcb')==geometry(pcb)
    master=base/'gerber/PP417-C-single-DRAFT.zip'
    with zipfile.ZipFile(master) as a,zipfile.ZipFile(root/'gerber/PP417-C-single-DRAFT.zip') as b:
        assert sorted(a.namelist())==sorted(b.namelist())
        for n in a.namelist():
            if n.endswith('.drl'):
                def holes(z):return [line for line in z.read(n).splitlines() if not line.startswith(b';')]
                assert holes(a)==holes(b),n
    print('PASS: shared geometry and drill files')
    project=root/'check/pulser-417/pulser-417.kicad_pcb'
    verify.cli('pcb','render','--side','bottom','--zoom','.69','--rotate','-32,0,-32','--quality','basic','--background','opaque','-o',root/'docs/assembly.png',project)
    verify.cli('pcb','export','step','--no-dnp','--drill-origin','-o',root/'board.step',project)
    for sub in ('docs','assembly'):
        for p in (root/sub).iterdir():
            shutil.copy(p,out/p.name.replace('-C-','-C-SMA-').replace('-C.','-C-SMA.'))
    shutil.copy(master,out/'PP417-C-SMA-single-DRAFT.zip')
    shutil.copy(root/'board.step',out/'board.step')
    with zipfile.ZipFile(out/'PP417-C-SMA-review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ('PP417-C-SMA-single-DRAFT.zip','BOM-C-SMA.csv','CPL-C-SMA.csv','assembly-note.txt','assembly.png','bottom.png','top.png'):
            z.write(out/name,name)
    print('PASS: fitted SMA / LEMO DNP')
