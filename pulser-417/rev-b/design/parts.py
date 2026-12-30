"""Rev B design source. Dimensions in mm, origin at PCB top left, viewed from top."""
from pathlib import Path
import csv, json, uuid, math
ROOT=Path(__file__).resolve().parents[1]
PCB=ROOT/'pcb'
SCH=ROOT/'schematics'
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'nobukoba/electronics/417/B/'+s))
def write(f,t): f.write_text(t.strip()+'\n',encoding='utf8')
def xy(x,y):return f'{x:.4f} {y:.4f}'
catalog={
'gate':('SN74LVC1G132DBVR','C403723','Texas Instruments','SOT23_5'),
'clip':('3034TR','C5213768','Keystone','CR2032_3034TR'),
'ufl':('U.FL-R-SMT-1(80)','C88374','Hirose','UFL_R_SMT_1'),
'105k':('0603WAF1053T5E','C16840','UNI-ROYAL','R0603'),
'330':('0603WAF3300T5E','C23138','UNI-ROYAL','R0603'),
'91':('0603WAF910JT5E','C25199','UNI-ROYAL','R0603'),
'150':('0603WAF1500T5E','C22808','UNI-ROYAL','R0603'),
'1n':('CC0603JRNPO9BN102','C106246','YAGEO','C0603'),
'12p':('CGA3E2C0G1H120JT0Y0N','C342888','TDK','C0603'),
'100n':('CC0603KRX7R9BB104','C14663','YAGEO','C0603'),
'4n7':('0603B472K500NT','C53987','FH','C0603'),
'10u':('CL21A106KAYNNNE','C15850','Samsung','C0805')}
# SHIELD is battery positive and zero reference. VEE is battery negative.
P='SHIELD'
N='VEE'
# key, nets in pad order, center x/y, counterclockwise rotation
parts={
'U1':('gate',['TIME','EN',N,'CLK',P],24.8,10.5,0),
'U2':('gate',[P,'DELAY',N,'INV',P],17.8,6.5,0),
'U3':('gate',['INV','CLK',N,'DRV',P],13.85,11.45,0),
'R1':('105k',['CLK','TIME'],24.8,5.7,0),
'C1':('1n',['TIME',N],28.55,8.2,0),
'R2':('330',['CLK','DELAY'],18.95,10.6,90),
'C2':('12p',['DELAY',N],21,7.35,-90),
'R3':('105k',['OUT',N],6.1,16.55,-90),
'R4':('105k',['OUT','EN'],7.4,18.85,0),
'C6':('1n',['EN',N],27.5,17.5,180),
'R5':('91',['MATCH','DRV'],10.2,12.4,0),
'R6':('150',['MATCH',P],8.5,14.5,-90),
'C7':('4n7',['OUT','MATCH'],6.85,12.4,0),
'C3':('100n',[P,N],24.75,7.65,0),
'C4':('100n',[P,N],17.8,3.7,0),
'C5':('100n',[P,N],13.45,8.6,0),
'C8':('10u',[P,N],13.2,16.7,0),
'BT1':('clip',[P,N,P],19.3,12.4,0),
'J1':('ufl',['OUT',P,P],6.35,12.4,0)}
holes=[(x,y) for x in (5.1,29.9) for y in (2.4,22.4)]
cutback=2.4
parts={r:(k,n,round(x-cutback,4),y,a) for r,(k,n,x,y,a) in parts.items()}
holes=[(round(x-cutback,4),y) for x,y in holes]
nets=['']+sorted({n for k,ns,*_ in parts.values() for n in ns})
number=nets.index
def value(k):return {'gate':'74LVC1G132','clip':'CR2032 / 3034TR','ufl':'U.FL 50R'}.get(k,k)
def padlist(fp):
    # Pad geometry as mounted. No paste on bare battery terminal.
    if fp=='SOT23_5':
        return [(1.3,y,1.1,.6,'B',True) for y in (-.95,0,.95)]+[(-1.3,y,1.1,.6,'B',True) for y in (.95,-.95)]
    if fp=='CR2032_3034TR':
        return [(0,-10.985,5.8,1.8,'F',True),(0,0,5,5,'F',False),(0,10.985,5.8,1.8,'F',True)]
    if fp=='UFL_R_SMT_1':
        # C88374 SMD pattern, pin 1 toward front. Coordinates after rotation.
        return [(-1.525,0,1.05,1,'F',True),(0,1.475,2.2,1.05,'F',True),(0,-1.475,2.2,1.05,'F',True)]
    a,w,h=(1,1,1.35) if fp=='C0805' else (.85,.9,.95)
    return [(x,0,w,h,'B',True) for x in (-a,a)]
