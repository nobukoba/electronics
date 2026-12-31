# Generate Y3 in isolation. No order package is released.
from pathlib import Path
import shutil,tempfile,sys,os,subprocess
root=Path(__file__).resolve().parents[1]
dest=root/'timing/Y3'
dest.mkdir(exist_ok=True)
opt=dict(R2='330',C2='10p',R7='100k',R6='2k2',R9='2R2',C7='1n5',C10='91p',L1='18nH',L2='27R',R10='100',R11='330',C6='100n',R14='27')
extras={'18nH':('LQW18AN18NG0ZD','C2043635','Murata','L0603'),
        '91p':('0603N910J500CT','C3876712','Walsin','C0603'),
        '1n5':('GRM1885C1H152JA01D','C162204','Murata','C0603'),
        '47R':('0402WGF470JTCE','C25118','UNI-ROYAL','R0402'),
        '10R':('0402WGF100JTCE','C25077','UNI-ROYAL','R0402')}
for k,d,c in [('330','3300','C23138'),('2R2','220K','C22939'),('2k2','2201','C4190'),('27R','270J','C25190'),('100','1000','C22775'),('27','270J','C25190')]:
    extras[k]=('0603WAF'+d+'T5E',c,'UNI-ROYAL','R0603_RF' if k=='27R' else 'R0603')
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
    edit('parts.py',('C12=','R14='),("'C12':","'R14':"),("['BASE','LOGIC']","['BASE','ZDRV']"),("ns})","ns}|{'ZDRV'})"),("    if fp=='SW_MSK12C02':","    if fp=='R0402':return [(x,0,.55,.64,'B',True) for x in (-.51,.51)]\n    if fp=='SW_MSK12C02':"),("{'C14','R10'}","{'C14','C9'}"))
    with (work/'design/parts.py').open('a') as f:
        f.write(f'\ncatalog.update({extras!r})\nfor ref,k in {opt!r}.items():parts[ref]=(k,*parts[ref][1:])\n')
        f.write("parts['R13']=('10R',['OUT','MATCH'],6.86+front,11.25,0)\n")
        f.write("parts['R15']=('47R',['ZDRV','LOGIC'],15.85+front,14.9,0)\n")
    edit('board.py',("track('LOGIC',(16.2,13.21),(16.2,14.26),(16.74,14.80),(17.6625,14.8))","track('ZDRV',(16.2,13.21),(15.34,14.07),(15.34,14.9))\ntrack('LOGIC',(16.36,14.9),(17.6625,14.8))"),('(zone_connect 1)','(zone_connect 2)'),("model={","model={'R0402':'Resistor_SMD.3dshapes/R_0402_1005Metric.step',"),("cx,cy={","cx,cy={'10R':(.94,.46),'47R':(.94,.46),"),('# Fast path', '''track('OUT',(6,12.4),(6.35,11.25),w=.32)
track('MATCH',(7.7,12.4),(7.37,11.25),w=.32)
# Fast path'''))
    edit('schematic.py',("place('C12',","place('R14',"),("place('R11',","place('R15',137.16,69.85)\nplace('R11',"),("place('R7',","place('R13',225.0,111.76)\nplace('R7',"),
         ('225.0,111.76','224.79,111.76'),('REV Y     |','REV Y3    |'),('(rev "Y")','(rev "Y3")'),
         ('Load-gated oscillator','Oscillator with EN bias'),
         ('EN goes high with a DC path from OUT to SHIELD.','R4/C6 delay EN. R13 biases OUT with no cable.'),
         ('C7 blocks DC. R3 applies a small sense current.','R13 across C7 shapes recovery. Use SW1 to stop.'),
         ('L2 = 10 ohm. Omit C14 and R10.','L2 = 27 ohm. DNP C9, C14.'),
         ('3.5 ns','3.4 ns'))
    def run(*args):
        try:subprocess.run(args,cwd=work,check=True)
        except subprocess.CalledProcessError:
            if (work/'zones.rpt').exists():print((work/'zones.rpt').read_text(encoding='utf8'),flush=True)
            raise
    for script in ['board','schematic']:run(sys.executable,'design/'+script+'.py')
    run(os.getenv('KICAD_CLI','kicad-cli'),'pcb','drc','--refill-zones','--save-board','--exit-code-violations','-o','zones.rpt','pcb/pulser-417.kicad_pcb')
    assert '(filled_polygon' in (work/'pcb/pulser-417.kicad_pcb').read_text(encoding='utf8')
    run(sys.executable,'design/verify.py')
    if os.getenv('Y3_WORK'):
        shutil.copytree(work,os.environ['Y3_WORK'],dirs_exist_ok=True)
    for src in ['docs/circuit.pdf','docs/bottom.png','pcb/pulser-417.kicad_pcb','schematics/pulser-417.kicad_sch','pcb/pulser-417.kicad_pro','assembly/parts-Y.csv']:
        shutil.copy(work/src,dest/Path(src).name.replace('parts-Y','parts-Y3-DNP-J1'))
