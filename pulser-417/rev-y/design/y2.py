# Generate Y2 in isolation. No order package is released.
from pathlib import Path
import shutil,tempfile,sys,os,subprocess
root=Path(__file__).resolve().parents[1]
dest=root/'timing/Y2'
dest.mkdir(exist_ok=True)
opt=dict(R2='330',C2='10p',R7='100k',R6='51',R9='1R5',C7='680p',C10='56p',L1='56nH',L2='20')
extras={'56nH':('LQW18AN56NG00D','C98079','Murata','L0603'),
        '56p':('0603CG560J500NT','C1676','FH','C0603'),
        '680p':('0603CG681J500NT','C327426','FH','C0603')}
for k,d,c in [('330','3300','C23138'),('100k','1003','C25803'),('51','510J','C23197'),
              ('1R5','150K','C22769'),('20','200J','C22950')]:
    extras[k]=('0603WAF'+d+'T5E',c,'UNI-ROYAL','R0603_RF' if k=='20' else 'R0603')
extras['8R2']=('NQ02WGF820KTCE','C2779893','UNI-ROYAL','R0402')
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    for path in ['pcb/PP417.pretty','schematics','docs','gerber','assembly','jlcpcba']:
        (work/path).mkdir(parents=True,exist_ok=True)
    shutil.copytree(root/'design',work/'design')
    for path in ['pcb/J1.step','schematics/pulser-417.kicad_pro']:
        shutil.copy(root/path,work/path)
    def edit(name,*edits):
        path=work/'design'/name
        txt=path.read_text(encoding='utf8')
        for a,b in edits:
            assert a in txt,a
            txt=txt.replace(a,b)
        path.write_text(txt,encoding='utf8')
    edit('parts.py',("    if fp=='SW_MSK12C02':","    if fp=='R0402':return [(x,0,.55,.64,'B',True) for x in (-.51,.51)]\n    if fp=='SW_MSK12C02':"),("{'C14','R10'}","{'C14','R10','C9','C12'}"))
    with (work/'design/parts.py').open('a') as f:
        f.write(f'\ncatalog.update({extras!r})\nfor ref,k in {opt!r}.items():parts[ref]=(k,*parts[ref][1:])\n')
        f.write("parts['R13']=('8R2',['OUT','MATCH'],6.86+front,11.25,0)\n")
    edit('board.py',('(zone_connect 1)','(zone_connect 2)'),("model={","model={'R0402':'Resistor_SMD.3dshapes/R_0402_1005Metric.step',"),("cx,cy={","cx,cy={'8R2':(.94,.46),"),('# Fast path', '''track('OUT',(6,12.4),(6.35,11.25),w=.32)
track('MATCH',(7.7,12.4),(7.37,11.25),w=.32)
# Fast path'''))
    edit('schematic.py',("place('R7',","place('R13',225.0,111.76)\nplace('R7',"),
         ('225.0,111.76','224.79,111.76'),('REV Y     |','REV Y2    |'),('(rev "Y")','(rev "Y2")'),
         ('Load-gated oscillator','Oscillator with EN bias'),
         ('EN goes high with a DC path from OUT to SHIELD.','R13 and R6 bias EN high even without a cable.'),
         ('C7 blocks DC. R3 applies a small sense current.','R13 across C7 shapes recovery. Use SW1 to stop.'),
         ('L2 = 10 ohm. Omit C14 and R10.','L2 = 20 ohm. DNP C9, C12, C14, R10.'),
         ('3.5 ns','4.0 ns'))
    def run(*args):subprocess.run(args,cwd=work,check=True)
    for script in ['board','schematic']:run(sys.executable,'design/'+script+'.py')
    run(os.getenv('KICAD_CLI','kicad-cli'),'pcb','drc','--refill-zones','--save-board','--exit-code-violations','-o','zones.rpt','pcb/pulser-417.kicad_pcb')
    assert '(filled_polygon' in (work/'pcb/pulser-417.kicad_pcb').read_text(encoding='utf8')
    run(sys.executable,'design/verify.py')
    if os.getenv('Y2_WORK'):
        shutil.copytree(work,os.environ['Y2_WORK'],dirs_exist_ok=True)
    for src in ['docs/circuit.pdf','docs/bottom.png','pcb/pulser-417.kicad_pcb','schematics/pulser-417.kicad_sch','pcb/pulser-417.kicad_pro','assembly/parts-Y.csv']:
        shutil.copy(work/src,dest/Path(src).name.replace('parts-Y','parts-Y2-DNP-J1'))
