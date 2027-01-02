"""Rebuild independent Q21 from Q20 and the matching Rev A schematic."""
from pathlib import Path
import re,uuid,shutil,os
os.chdir(Path(__file__).resolve().parent)
p=Path('../q20')
sch=Path('../../schematics')
for name in ['sg32.kicad_dru','sg32.kicad_pro']:shutil.copy(p/name,name)
for name in ['SG32.kicad_sym','sym-lib-table','fp-lib-table']:shutil.copy(sch/name,name)
read=lambda f:f.read_text(encoding='utf8')
def put(f,s):Path(f).write_text(s,encoding='utf8')
pcb=read(p/'sg32.kicad_pcb').replace('REV A   Q20','REV A   Q21')
put('fp-lib-table',read(sch/'fp-lib-table').replace('../pcb/','../../pcb/'))
s=read(sch/'sg32.kicad_sch')
parts=re.findall(r'(?ms)^\t\(footprint .*?^\t\)$',pcb)
cap,=[x for x in parts if '"C72"' in x]
lines=s.splitlines()
idx=next(i for i,x in enumerate(lines) if 'lib_id "SG32:C72"' in x)
sym='\n'.join(lines[idx-4:idx+1])
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sg32/q21/'+x))
def renew(a,r):return re.sub(r'(?<=uuid )"?[a-f0-9-]{36}"?',lambda m:m[0].replace(m[0].strip('"'),uid(r+m[0].strip('"'))),a)
extra=''
cpl=read(p/'CPL-Q20.csv').rstrip()
for ref,x,y,net,dy in [('C75',104.0,79.8,'EXT5',25.4),('C76',104.45,84.3,'DAMP',50.8)]:
    b=renew(sym,ref).replace('"C72"','"'+ref+'"').replace('"DAMP"','"'+net+'"')
    for val in [403.86,397.51,400.05]:b=b.replace(f'{val:.3f}',f'{val+dy:.3f}')
    s=s.replace('(sheet_instances', '\n'+b+'\n(sheet_instances')
    old=re.search(r'in_bom yes\)\(on_board yes\)\(uuid ([\w-]+)',sym)[1]
    extra+=renew(cap,ref).replace(old,uid(ref+old)).replace('"C72"','"'+ref+'"').replace('(at 102 84.3 -90)',f'(at {x} {y} -90)').replace('"/DAMP"','"/'+net+'"')+'\n'
    cpl+=f'\n{ref},{x-100:.2f},{132-y:.2f},Top,270'
s=re.sub(r'(lib_id "SG32:(?:TP|H)\d+"[^\n]*?\(in_bom )yes',r'\g<1>no',s)
put('sg32.kicad_sch',s)
put('CPL-Q21.csv',cpl+'\n')
put('BOM-without-J1.csv',read(p/'BOM-without-J1.csv').replace('C13,C72"','C13,C72,C75,C76"'))
def trace(x,y,a,b,net='GND',width=.5):
    global extra
    extra+=f'\t(segment (start {x} {y})(end {a} {b})(width {width})(layer "F.Cu")(net "/{net}")(uuid "{uid(str((x,y,a,b)))}"))\n'
def via(x,y):
    global extra
    extra+=f'\t(via (at {x} {y})(size 0.41)(drill 0.2)(layers "F.Cu" "B.Cu")(net "/GND")(uuid "{uid(str((x,y)))}"))\n'
trace(103.5,76.35,104.0,77.3,'EXT5',.75)
trace(104.0,77.3,104.0,78.85,'EXT5',.75)
trace(102,83.35,104.45,83.35,'DAMP')
trace(103.3,85.25,104.45,85.25)
for y in [80.75,85.25]:
    for dx,dy in [(0,1.05),(1.25,0)]:
        if y==85.25 and dx:continue
        x=104.0 if y<82 else 104.45
        trace(x,y,x+dx,y+dy)
        via(x+dx,y+dy)
for dy in [0,14,28]:
    for x,y,a,b in [(116.55,78,116.55,78.65)]:
        trace(x,y+dy,a,b+dy)
        via(a,b+dy)
pcb=pcb.replace('\n\t(segment\n','\n'+extra+'\t(segment\n',1)
assert pcb.count('(via\n')==394 and 'C75' in pcb
put('sg32.kicad_pcb',pcb)
# Name isolated no-connect pads like the schematic without adding copper.
import xml.etree.ElementTree as ET,subprocess
cli=os.environ.get('KICAD_CLI','C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o','nets.xml','sg32.kicad_sch'],check=True)
nc={}
for net in ET.parse('nets.xml').findall('.//nets/net'):
    if net.get('name').startswith('unconnected-'):
        node,=net.findall('node')
        nc[node.get('ref'),node.get('pin')]=net.get('name')
for a in parts:
    ref=re.search(r'property "Reference" "(.*?)"',a)[1]
    b=a
    for (r,pin),net in nc.items():
        if ref!=r:continue
        pattern=r'(?ms)^\t\t\(pad "'+re.escape(pin)+r'" .*?^\t\t\)'
        pad,=re.findall(pattern,b)
        assert '(net "' not in pad
        b=b.replace(pad,pad[:-1]+f'(net "{net}"))')
    pcb=pcb.replace(a,b)
put('sg32.kicad_pcb',pcb)
Path('nets.xml').unlink()
