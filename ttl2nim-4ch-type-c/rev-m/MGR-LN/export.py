import csv
from pathlib import Path
import pcbnew as k
d=Path(__file__).resolve().parent
b=k.LoadBoard(str(d/'pcb/ttl2nim-mgr.kicad_pcb'))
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
 ('C10','1n','Samsung','CL10B102KB8NNNC','C1588'),('R51','15R','Vishay','CRCW060315R0FKEAHP','C313670')]:
 parts.append(dict(zip(parts[0],[ref,'1',value,maker,mpn,lcsc,'https://jlcpcb.com/partdetail/'+lcsc])))
parts=[p for p in parts if p['Value'] not in ('10p','510R')]
for p in parts:
 val=p['Value']
 if val=='1R':p['Refs']='R6,R7,R8'
 if val=='1n':p['Refs']='C4,C10,C12,C22,C32,C42'
 if val=='100n':p['Refs']='C11,C13,C14,C21,C23,C24,C31,C33,C34,C41,C43,C44'
 if val=='47R':p['Refs']='R14,R24,R34,R44'
 p['Qty']=str(len(p['Refs'].split(',')))
for refs,value,maker,mpn,code in [
 ('D1','PMEG2010ER','Nexperia','PMEG2010ER,115','C82288'),
 ('R5,R9,R10,R50','10R','Vishay','CRCW060310R0FKEAHP','C313648'),
 ('R15,R25,R35,R45','430R','UNI-ROYAL','0603WAF4300T5E','C23170'),
 ('R13,R23,R33,R43','560R','UNI-ROYAL','0603WAF5600T5E','C23204'),
 ('D2,D3,D4,D5,D11,D12','TPD1E05U06DPYR','Texas Instruments','TPD1E05U06DPYR','C436349'),
 ('D6,D7,D8,D9','TPD1E01B04DPYR','Texas Instruments','TPD1E01B04DPYR','C779389'),
 ('D10','TPD1E10B06DPYR','Texas Instruments','TPD1E10B06DPYR','C48260')]:
 parts.append(dict(zip(parts[0],[refs,len(refs.split(',')),value,maker,mpn,code,'https://jlcpcb.com/partdetail/'+code if code else ''])))
parts=[p for p in parts if p['Value'] not in ('4.7u','10u')]
for p in parts:
 if p['Value']=='1n':
  p.update(Refs='C10,C12,C22,C32,C42',Qty='5')
for refs,value,maker,mpn,code in [
 ('C1,C3,C5,C6,C7,C8','10u','Samsung','CL10A106MA8NRNC','C96446'),
 ('C4','10n','Fenghua','0603B103K500NT','C57112')]:
 parts.append(dict(zip(parts[0],[refs,len(refs.split(',')),value,maker,mpn,code,'https://jlcpcb.com/partdetail/'+code])))
fp={f.GetReference():f for f in b.GetFootprints() if f.GetReference()[0]!='H'}
test={r:f for r,f in fp.items() if r.startswith('TP')}
assert len(fp)==98 and len(test)==9
for r,f in test.items():
 assert f.GetAttributes() & k.FP_EXCLUDE_FROM_BOM and f.GetAttributes() & k.FP_EXCLUDE_FROM_POS_FILES
 pad=f.FindPadByNumber('1')
 assert pad.IsOnLayer(k.F_Mask) and not pad.IsOnLayer(k.F_Paste) and pad.GetSizeX()==pad.GetSizeY()==1000000
 assert f.GetValue()==pad.GetNetname()
refs=[r for p in parts for r in p['Refs'].split(',')]
assert len(refs)==len(set(refs))==89 and set(refs)==set(fp)-set(test)
pins={}
for r,f in fp.items():
 for p in f.Pads():
  if not p.GetNumber():continue
  assert pins.setdefault((r,p.GetNumber()),p.GetNetname())==p.GetNetname()
expected={(r['Reference'],r['Pin']):r['Net'] for r in read(d.parent/'schematics/connections.csv')}
for r,ns in dict(D1='VBLOCK VBUS',U2='VBLOCK GND VBLOCK CT VSW VSW',C9='VBLOCK DAMP',R51='DAMP GND',C10='CT GND',
 R10='VSW VUSB',R50='VSW VUSB',C8='VUSB GND',R5='VSW VPUMP',R9='VSW VPUMP',
 C1='VPUMP GND',U1='VRAW GND VPUMP VPUMP FLYP FLYN').items():
 for i,n in enumerate(ns.split(),1):expected[r,str(i)]=n
for i in range(1,5):
 for pin in '12':del expected[f'C{i}5',pin]
for i,net in enumerate(['IN1','IN2','IN3','IN4','NIM1','NIM2','NIM3','NIM4','VBUS','CC1','CC2'],2):
 expected[f'D{i}','1']=net
 expected[f'D{i}','2']='GND'
for i,n in enumerate('VSW VUSB GND VCMP VREF VAMP VNEG GND GND'.split(),1):expected[f'TP{i}','1']=n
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
assert len(cpl)==81
assert {r for r,f in fp.items() if f.IsDNP()}==set()
for row in read(d.parent/'assembly/CPL-M-DRAFT.csv'):
 if row['Designator'] not in ['R15','R25','R35','R45','R1','R6','C5','R2','R5','R9','C15','C25','C35','C45']:assert row in cpl,row
write(d/'assembly/parts.csv',parts)
write(d/'assembly/BOM-MGR-LN-DRAFT.csv',bom)
write(d/'assembly/CPL-MGR-LN-DRAFT.csv',cpl)
write(d/'assembly/manual.csv',read(d.parent/'assembly/manual.csv'))
write(d/'schematics/connections.csv',[dict(Reference=r,Pin=i,Net=n) for (r,i),n in sorted(pins.items())])
print(len(pins),'pin nets OK, 81 PCBA + 8 manual + 9 bare TPs')
