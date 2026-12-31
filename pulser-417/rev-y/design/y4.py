# Generate Y4 in isolation. No order package is released.
from pathlib import Path
import shutil,tempfile,sys,os,subprocess
root=Path(__file__).resolve().parents[1]
gnd=os.getenv('Y4_GND')=='1'
dest=root/'timing/Y4'/('gnd' if gnd else 'board')
dest.mkdir(exist_ok=True)
opt=dict(R2='330',C2='10p',R7='100k',R6='2k2',R9='2R2',C7='1n5',C10='91p',L1='18nH',L2='27R',R10='100',R11='270',C6='100n',R14='27')
extras={'270':('0603WAF2700T5E','C22966','UNI-ROYAL','R0603'),
        '12p':('CL10C120JB8NNNC','C38523','Samsung','C0603'),
        'TLV803S':('TLV803SDBZR','C132016','Texas Instruments','SOT23_UV'),'18nH':('LQW18AN18NG0ZD','C2043635','Murata','L0603'),
        '91p':('0603N910J500CT','C3876712','Walsin','C0603'),
        '1n5':('GRM1885C1H152JA01D','C162204','Murata','C0603'),
        '47R':('0402WGF470JTCE','C25118','UNI-ROYAL','R0402'),
        '15R':('0402WGF150JTCE','C25083','UNI-ROYAL','R0402')}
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
    edit('parts.py',("if fp=='SOT23_RF':","if fp in ('SOT23_RF','SOT23_UV'):"),('C12=','R14='),("'C12':","'R14':"),("['BASE','LOGIC']","['BASE','ZDRV']"),("ns})","ns}|{'ZDRV'})"),("    if fp=='SW_MSK12C02':","    if fp=='R0402':return [(x,0,.55,.64,'B',True) for x in (-.51,.51)]\n    if fp=='SW_MSK12C02':"),("{'C14','R10'}","{'C14','C9'}"))
    with (work/'design/parts.py').open('a') as f:
        f.write(f'\ncatalog.update({extras!r})\nfor ref,k in {opt!r}.items():parts[ref]=(k,*parts[ref][1:])\n')
        f.write("parts['R13']=('15R',['OUT','MATCH'],6.86+front,11.25,0)\n")
        f.write("parts['R15']=('47R',['ZDRV','LOGIC'],15.85+front,14.9,0)\n")
        f.write("parts['C16']=('12p',['BASE',N],14.96+front,6.56,90)\n")
        f.write("parts['U5']=('TLV803S',[N,'EN','VIN'],14.85+front,18.25,180)\n")
        f.write("parts['C5']=('100n',[P,N],12.72+front,7.18,0)\n")
    edit('board.py',("cx,cy={","cx,cy={'TLV803S':(1.68,1.55),"),("model={","model={'SOT23_UV':'Package_TO_SOT_SMD.3dshapes/SOT-23.step',"),
         ("14.3,7.18,14.3,6.15","13.57,7.18,13.57,6.15"),("12.6,7.18","11.87,7.18"),
         ("14.1,5.35","14.1,4.5"),("14.2,18.45","9.45,20.0"),("14.2,17.5","10.25,5.5"),("15.75,17.8","15.03,17.25"),("PP417  Y'","PP417 Y4'"),
         ('(9.1,19.7),(27,19.7)', '(9.1,19.7),(12.95,19.7),(12.95,18.20),(13.85,17.30),(14.65,17.30),(14.94,17.59),(16.63,17.59),(17.15,18.11),(17.15,19.7),(27,19.7)'),
         ('# Fast path', """track('BASE',(14.8,8.78),(14.96,8.62),(14.96,7.41),w=.22)
track(N,(14.96,5.71),(13.57,6.15))
track(N,(13.85,19.2),(14.68,19.2))
via(N,14.68,19.2)
track('VIN',(15.85,18.25),(15.85,21.39),(16.16,21.70),w=.30)
# Fast path"""))
    edit('schematic.py',("['R3']","[]"),("place('R12',","place('R3',31.75,107.95)\nplace('R12',"),("define('COAX'", """define('UV','U',rect(-8.89,6.35,8.89,-6.35),
    [(-12.7,-2.54,0,3.81,'GND','passive'),(12.7,0,180,3.81,'~RESET','open_collector'),(-12.7,2.54,0,3.81,'VDD','passive')])
define('COAX'"""),("key='LDO'","key='UV' if r=='U5' else 'LDO'"),
         ("place('U4',","place('U5',57.15,96.52)\nplace('C16',139.70,90.17)\nplace('U4',"))
    edit('board.py',("track('LOGIC',(16.2,13.21),(16.2,14.26),(16.74,14.80),(17.6625,14.8))","track('ZDRV',(16.2,13.21),(15.34,14.07),(15.34,14.9))\ntrack('LOGIC',(16.36,14.9),(17.6625,14.8))"),('(zone_connect 1)','(zone_connect 2)'),("model={","model={'R0402':'Resistor_SMD.3dshapes/R_0402_1005Metric.step',"),("cx,cy={","cx,cy={'15R':(.94,.46),'47R':(.94,.46),"),('# Fast path', '''track('OUT',(6,12.4),(6.35,11.25),w=.32)
track('MATCH',(7.7,12.4),(7.37,11.25),w=.32)
# Fast path'''))
    edit('schematic.py',("place('C12',","place('R14',"),("place('R11',","place('R15',137.16,69.85)\nplace('R11',"),("place('R7',","place('R13',225.0,111.76)\nplace('R7',"),
         ('225.0,111.76','224.79,111.76'),('REV Y     |','REV Y4    |'),('(rev "Y")','(rev "Y4")'),
         ('Load-gated oscillator','Oscillator with EN bias'),
         ('EN goes high with a DC path from OUT to SHIELD.','U5 pulls EN low below 2.93 V (VIN nominal).'),
         ('C7 blocks DC. R3 applies a small sense current.','R13 across C7 shapes recovery. Use SW1 to stop.'),
         ('L2 = 10 ohm. Omit C14 and R10.','L2 = 27 ohm. DNP C9, C14.'),
         ('3.5 ns','3.4 ns'))
    if gnd:
        edit('parts.py',("P='SHIELD'","P='GND'"))
        edit('board.py',("'SHIELD'", "'GND'"),
             ("('GND',15.75,16.35,1.35,15.03,17.25)]", """('GND',16.15,15.98,.84,15.07,16.12),
 ('VIN',15.85,20.46,.76,16.99,20.48),
 ('BASE',15.88,10.50,.62,16.93,10.71)]
track('BASE',(15.56,10.82),(15.88,10.50),w=.22)"""),
             ("'ldo','npn') else 0","'ldo','npn','TLV803S') else 0"),
             ("silk('C13',16.9,20.65)","silk('C13',16.32,24.96,size=.8)"),
             ("silk('PP417 Y4',9.8,2,'F')","""silk('PP417 Y4G',9.8,2,'F')
silk('G = GND 0V    2 = VEE -2.5V',15.1,1.0)
silk('11 VIN  B BASE',8.9,2.85)"""),
             ("silk(str(i) if n!=P else 'G'", "silk('B' if i==12 else str(i) if n!=P else 'G'"))
        edit('schematic.py',("'GND','power_in'","'VEE','power_in'"),("'GND','passive'","'VEE','passive'"),('SW1 ON feeds VIN. SHIELD = regulated +2.5 V.','GND = 0 V (J1 shell, regulated rail).'),
             ('VEE = battery negative. Do not ground VEE.','VEE = -2.5 V (battery negative).'),
             ("text('R1 / C1", "text('U1-U5 pin VEE = IC GND, not J1 GND.',19,193,1.22)\ntext('R1 / C1"),('2.93 V (VIN nominal)','2.93 V (VIN - VEE)'),
             ('reference = SHIELD only','reference = GND (0 V)'),
             ('1 BAT_P    2 VEE    G SHIELD (3, 10)','1 BAT_P    2 VEE (-2.5 V)    G GND (3, 10)'),
             ('Probe J1 with one 50 ohm termination.',"11 VIN (SW1 on)    B = 12 BASE (Q1)',116,181)\ntext('Probe J1 with one 50 ohm termination."),
             ("termination.',116,181","termination.',116,186"),
             ('REV Y4    |','REV Y4G   |'),('(rev "Y4")','(rev "Y4G")'))
        # Keep only essential assembly and probe markings on the small board.
        board=work/'design/board.py'
        txt=board.read_text('utf8')
        txt=txt[:txt.index("silk('PP417")]+(root/'design/y4g_silk.inc').read_text('utf8')+txt[txt.index("track('BASE',(14.8,8.78),(14.96"): ]
        txt=txt.replace('thickness .13','thickness .16').replace('size=.82','size=1.0')
        txt=txt.replace("lx,ly,'B',.8)","*probe_label[i])")
        txt=txt.replace("'min_clearance':.18", """'min_silk_clearance':.15,'min_text_height':1.0,'min_text_thickness':.15,
          'min_hole_clearance':.25,'min_hole_to_hole':.2,'min_clearance':.18""")
        txt=txt.replace("1.92 if k=='npn'", "1.85 if k=='npn'").replace("2.07 if k=='npn'", "2.00 if k=='npn'")
        # T-junction on VIN, removing the acute copper notch at U4.
        assert '(18,21.75),(17.14,22.05)' in txt
        txt=txt.replace('(16.16,21.7),(18,21.75)','(16.16,21.7),(17.14,21.75),(18,21.75)').replace('(18,21.75),(17.14,22.05)','(17.14,21.75)')
        board.write_text(txt,encoding='utf8')
        sch=work/'design/schematic.py'
        src=sch.read_text(encoding='utf8')
        layout=(root/'design/y4g_layout.inc').read_text(encoding='utf8')
        src=src[:src.index('def place(')]+layout+src[src.index("lib='"):]
        src=src.replace('font(1.12,hide)','font(1.25,hide)').replace('size 1.06 1.06','size 1.1 1.1').replace('stroke(width 0)(type default)','stroke(width .26)(type default)')
        sch.write_text(src,encoding='utf8')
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
        shutil.copy(work/src,dest/Path(src).name.replace('parts-Y','parts-Y4-DNP-J1'))
