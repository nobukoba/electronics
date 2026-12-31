from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
def read(name):
 with (root/'assembly'/name).open(encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def refs(rows,key='Designator'):
 items=[ref for row in rows for ref in row[key].split(',')]
 assert len(items)==len(set(items)),items
 return set(items)
parts=read('parts-M.csv')
assert all(int(p['Qty'])==len(p['Refs'].split(',')) for p in parts)
hand=refs(read('manual.csv'))
bom=refs(read('BOM-M-DRAFT.csv'))
assert hand=={f'J{i}' for i in range(1,9)}
assert len(bom)==66 and 'J9' in bom and not hand & bom
assert bom==refs(read('CPL-M-DRAFT.csv'))
assert refs(parts,'Refs')==hand|bom
with (root/'schematics/connections.csv').open() as f:
 pins={(p['Reference'],p['Pin']):p['Net'] for p in csv.DictReader(f)}
assert {r for r,n in pins}==hand|bom
for i in range(1,5):
 assert pins[f'J{i}','1']==pins[f'R{i}5','1']==pins[f'R{i}1','1']==f'IN{i}'
 assert pins[f'R{i}5','2']==pins[f'C{i}5','1']==pins[f'U{i}1','3']==f'LP{i}'
 assert pins[f'C{i}5','2']=='GND'
 assert pins[f'J{i+4}','1']==pins[f'R{i}4','2']==f'NIM{i}'
for i,pin in enumerate(['A5','B5'],1):
 assert pins['J9',pin]==pins[f'R{i}','1']==f'CC{i}'
 assert pins[f'R{i}','2']=='GND'
print('OK: 4 channels, 2 CC, 66 PCBA, 8 manual')
for rn,cn,before,after in [('R5','C1','VBUS','VUSB'),('R6','C5','VUSB','VCMP'),('R7','C6','VUSB','VAMP'),('R8','C7','VRAW','VNEG')]:
 assert pins[rn,'1']==before and pins[rn,'2']==pins[cn,'1']==after
 assert pins[cn,'2']=='GND'
assert pins['R9','1']=='VBUS' and pins['R9','2']=='VUSB'
assert pins['U1','1']==pins['C3','1']=='VRAW'
assert pins['U1','3']==pins['U1','4']=='VUSB'
assert pins['R3','1']=='VCMP'
for i in range(1,5):
 assert pins[f'U{i}1','5']==pins[f'C{i}1','1']=='VCMP'
 assert pins[f'U{i}2','6']==pins[f'U{i}2','5']==pins[f'C{i}3','1']=='VAMP'
 assert pins[f'U{i}2','2']==pins[f'C{i}4','1']=='VNEG'
print('OK: 4 power filters and bypass networks')
