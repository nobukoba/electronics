import csv
from pathlib import Path
import pcbnew as k
d=Path(__file__).resolve().parent
b=k.LoadBoard(str(d/'pcb/ttl2nim-mgp.kicad_pcb'))
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(path,rows):
 with path.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
parts=read(d.parent/'assembly/parts-M.csv')
for row in parts:
 if row['Value'] in ('4.7u','1u','1R'):
  row['Refs']={'4.7u':'C1,C5,C6,C7,C8','1u':'C2,C9','1R':'R5,R6,R7,R8,R9,R10,R50'}[row['Value']]
  row['Qty']=str(len(row['Refs'].split(',')))
for ref,value,maker,mpn,lcsc in [('U2','TPS22918DBVR','Texas Instruments','TPS22918DBVR','C131941'),
 ('C10','1n','Samsung','CL10B102KB8NNNC','C1588'),('R51','15R','UNI-ROYAL','0603WAF150JT5E','C22810')]:
 parts.append(dict(zip(parts[0],[ref,'1',value,maker,mpn,lcsc,'https://jlcpcb.com/partdetail/'+lcsc])))
fp={f.GetReference():f for f in b.GetFootprints() if f.GetReference()[0]!='H'}
assert len(fp)==81
refs=[r for p in parts for r in p['Refs'].split(',')]
assert len(refs)==len(set(refs))==len(fp) and set(refs)==set(fp)
pins={}
for r,f in fp.items():
 for p in f.Pads():
  if not p.GetNumber():continue
  assert pins.setdefault((r,p.GetNumber()),p.GetNetname())==p.GetNetname()
expected={(r['Reference'],r['Pin']):r['Net'] for r in read(d.parent/'schematics/connections.csv')}
for r,ns in dict(U2='VBUS GND VBUS CT VSW VSW',C9='VBUS DAMP',R51='DAMP GND',C10='CT GND',
 R10='VSW VUSB',R50='VSW VUSB',C8='VUSB GND',R5='VSW VPUMP',R9='VSW VPUMP',
 C1='VPUMP GND',U1='VRAW GND VPUMP VPUMP FLYP FLYN').items():
 for i,n in enumerate(ns.split(),1):expected[r,str(i)]=n
assert pins==expected,set(pins.items())^set(expected.items())
bom=[]
cpl=[]
for p in parts:
 if not p['LCSC']:continue
 ids=p['Refs'].split(',')
 name=str(fp[ids[0]].GetFPID().GetLibItemName())
 bom.append(dict(zip(['Comment','Designator','Footprint','LCSC Part #'],[p['Value'],p['Refs'],name,p['LCSC']])))
 for r in ids:
  f=fp[r]
  assert f.GetValue()==p['Value'] and f.GetLayer()==k.F_Cu and str(f.GetFPID().GetLibItemName())==name,(r,f.GetValue(),p)
  x=f.GetPosition().x/1e6-89.3
  y=100.5-f.GetPosition().y/1e6
  cpl.append(dict(zip(['Designator','Mid X','Mid Y','Layer','Rotation'],[r,f'{x:.3f}',f'{y:.3f}','Top',f'{f.GetOrientationDegrees()%360:.1f}'])))
assert len(cpl)==73
for row in read(d.parent/'assembly/CPL-M-DRAFT.csv'):
 if row['Designator']!='C5':assert row in cpl,row
write(d/'assembly/parts.csv',parts)
write(d/'assembly/BOM-MGP-DRAFT.csv',bom)
write(d/'assembly/CPL-MGP-DRAFT.csv',cpl)
write(d/'assembly/manual.csv',read(d.parent/'assembly/manual.csv'))
write(d/'schematics/connections.csv',[dict(Reference=r,Pin=i,Net=n) for (r,i),n in sorted(pins.items())])
print(len(pins),'pin nets OK, 73 PCBA + 8 manual')
