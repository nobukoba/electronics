"""Alternate population of Rev F. Regenerate with KiCad 10 and ngspice."""
from pathlib import Path
import os,shutil,subprocess,sys,tempfile,csv
here=Path(__file__).resolve().parent
f=here.parents[1]
def run(*args):
    subprocess.run(args,check=True)
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for name in ['pcb','schematics','design']:shutil.copytree(f/name,d/name)
    for name in ['assembly','docs','gerber']:(d/name).mkdir()
    def edit(name,*pairs):
        p=d/'design'/name
        s=p.read_text(encoding='utf8')
        for a,b in pairs:
            assert a in s,a
            s=s.replace(a,b)
        p.write_text(s,encoding='utf8')
    edit('parts.py',("'180'","'51'"),('0603WAF1800T5E','0603WAF510JT5E'),('C22828','C23197'),
         ("'51':", "'0':('0603WAF0000T5E','C21189','UNI-ROYAL','R0603'),\n'51':"),
         ("'R2':('51'", "'R2':('0'"),
         ("'91'","'560'"),('0603WAF910JT5E','0603WAF5600T5E'),('C25199','C23204'),
         ("'18p'","'82p'"),("'CL10C180JB8NNNC','C1647','Samsung'","'0603CG820J500NT','C1683','FH'"))
    edit('board.py',("    if k=='sma':\n        s[0]", """    if r=='C2' and not lib:
        s[0]=s[0].replace('(attr smd)','(attr smd dnp)')
    if k=='sma':
        s[0]"""))
    edit('schematic.py',('(dnp no)',"(dnp {'yes' if r=='C2' else 'no'})"),
         ('NEGATIVE PULSE GENERATOR','PMT ANALOG TEST'),('6 ns FWHM    /    -0.8 V','4.0 ns FWHM    /    -0.1 V'),
         ('R2 / C2 trim pulse width.','C2 DNP. C9 shapes the tail.'))
    edit('verify.py',("omit={'J1'}","omit={'J1','C2'}"),("            if ref in omit:","            if ref=='C2': continue\n            if ref in omit:"),('-F-','-F-FIT-'))
    for script in ['schematic','board']:run(sys.executable,d/'design'/(script+'.py'))
    run(os.getenv('KICAD_CLI','kicad-cli'),'pcb','drc','--refill-zones','--save-board','-o',d/'drc.rpt',d/'pcb/pulser-417.kicad_pcb')
    run(sys.executable,d/'design/verify.py')
    for fpath in (d/'assembly').glob('*-F-FIT-*.csv'):
        assert 'C2' not in [row['Designator'] for row in csv.DictReader(fpath.open())]
        shutil.copy(fpath,here)
    for name in ['circuit.pdf','PP417-F-FIT-KiCad.zip']:shutil.copy(d/'docs'/name,here)
