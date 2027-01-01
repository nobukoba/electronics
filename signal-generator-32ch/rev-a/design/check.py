"""Compare files after KiCad has parsed both. Does not assess manufacturer pin assignments."""
import csv,os,subprocess,tempfile,sys
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as k
os.chdir(Path(__file__).resolve().parents[1])
cli=Path(sys.executable).parent/'kicad-cli.exe'
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/'net.xml'
    subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o',out,'schematics/sg32.kicad_sch'],check=True)
    xml=ET.parse(out)
b=k.LoadBoard(str(Path('pcb/sg32.kicad_pcb').resolve()))
def normalize(n):return '-' if not n or n.startswith('unconnected-') else n.removeprefix('/')
sch={(t.get('ref'),t.get('pin')):normalize(n.get('name')) for n in xml.findall('.//nets/net') for t in n.findall('node')}
pcb={(f.GetReference(),p.GetNumber()):normalize(p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
expected={(r['ref'],r['pad']):r['net'] for r in csv.DictReader(open('schematics/connections.csv'))}
for src in [sch,pcb]:
    assert src==expected,list(src.items()^expected.items())[:12]
for i in range(32):
    for j,p in enumerate('PN'):
        n=f'CH{i:02}_{p}'
        assert pcb['J1',str(5+2*i+j)]==n
        assert sorted(r for (r,p),v in pcb.items() if v==n)==['J1','U1']
def verify(ref,expected):
    for p,n in expected.items():assert pcb[ref,str(p)]==n,(ref,p,n)
verify('R37',{1:'RAW5',2:'START'})
verify('C74',{1:'START',2:'GND'})
verify('U11',{1:'RAW5',2:'GND',3:'START',4:'CT',5:'-',6:'SOFT5'})
verify('C73',{1:'CT',2:'GND'})
verify('L4',{1:'SOFT5',2:'EXT5'})
verify('J3',{1:'RAW5',2:'GND',3:'-'})
assert b.FindFootprintByReference('J3').GetValue()=='PJ-102AH'
for pad in b.FindFootprintByReference('J3').Pads():
    hole=pad.GetDrillSize()
    assert (hole.x,hole.y)==((1000000,2000000) if pad.GetNumber()=='3' else (2000000,1000000))
verify('Y1',{1:'2V5',2:'GND',3:'OSC',4:'2V5'})
verify('U6',{1:'PG2',2:'GND',3:'SW3',4:'EXT5',5:'-',6:'FB3'})
verify('U2',{7:'USB_N',8:'USB_P',16:'FT_TCK',17:'FT_TDI',18:'FT_TDO',19:'FT_TMS',38:'FT_TX',39:'FT_RX',60:'PWREN_B',61:'EE_DI',62:'EE_CLK',63:'EE_CS'})
verify('U3',dict(enumerate('FCS_B D01 D02 GND D00 CCLK D03 2V5'.split(),1)))
verify('U7',dict(enumerate('EE_CS EE_CLK EE_DI EE_DO GND - - USB3V3'.split(),1)))
verify('U8',{2:'USB3V3',3:'USB3V3',10:'UART_TO_FPGA',11:'TMS',12:'TDI',13:'TCK_SRC'})
verify('U9',{2:'GND',4:'FT_TDO',5:'FT_RX',12:'UART_FROM_FPGA',13:'TDO'})
verify('U1',{'M7':'2V5','M8':'GND','M9':'GND','B11':'D00','B12':'D01','A8':'CCLK','C11':'FCS_B'})
verify('R31',{1:'TCK_SRC',2:'TCK'})
refs=[f.GetReference() for f in b.GetFootprints() if not f.GetReference().startswith(('H','TP'))]
bom=list(csv.DictReader(open('assembly/BOM-A-DRAFT.csv')))
indexed={ref:r for r in bom for ref in r['Designator'].split(',')}
for ref,part in zip('R19 R20 R22 R23 R25 R26'.split(),'C861536 C190610 C723637 C190610 C705766 C190610'.split()):
    assert indexed[ref]['LCSC Part #']==part
    assert indexed[ref]['Comment']==b.FindFootprintByReference(ref).GetValue()+' 0.1%'
assert sorted(refs)==sorted(r for row in bom for r in row['Designator'].split(','))==sorted(t['Designator'] for t in csv.DictReader(open('assembly/CPL-A-DRAFT.csv')))
print('PASS',len(expected),'pin numbers;',len(refs),'BOM/CPL placements;',len(bom),'types;',len(b.GetTracks()),'track segments; open sourcing:',[r['Designator'] for r in bom if not r['LCSC Part #']])
print('No physical polarity, timing, stock or signal integrity verification.')


from fpga_check import check_fpga
check_fpga(b,pcb,k)

origin=b.GetDesignSettings().GetAuxOrigin()
assert (origin.x,origin.y)==(100000000,132000000)
for row in csv.DictReader(open('assembly/CPL-A-DRAFT.csv')):
    f=b.FindFootprintByReference(row['Designator'])
    v=f.GetPosition()-origin
    assert abs(v.x/1e6-float(row['Mid X']))<.00001 and abs(-v.y/1e6-float(row['Mid Y']))<.00001,row
    assert row['Layer']=='Top' and f.GetLayer()==k.F_Cu and (f.GetOrientationDegrees()-float(row['Rotation']))%360==0,row
print('CPL coordinates and KiCad rotations OK')

conn=b.GetConnectivity()
from collections import Counter
counts=Counter()
for v in b.GetTracks():
    if not isinstance(v,k.PCB_VIA): continue
    layers=[l for l in [k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu] if conn.IsConnectedOnLayer(v,l)]
    counts[len(layers)]+=1
    if len(layers)<2:print('VIA REVIEW',v.GetNetname(),v.GetPosition(),layers)
print('Connected layers per via',counts)
assert counts and min(counts)>=2
