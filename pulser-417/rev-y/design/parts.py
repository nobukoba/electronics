"""Rev Y design source. Dimensions in mm, origin at PCB top left, viewed from top."""
from pathlib import Path
import csv, json, uuid, math
ROOT=Path(__file__).resolve().parents[1]

SMA_ONLY=(ROOT/'sma-only.flag').exists()
PCB=ROOT/'pcb'
SCH=ROOT/'schematics'
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'nobukoba/electronics/417/Y/'+s))
def write(f,t): f.write_text(t.strip()+'\n',encoding='utf8')
def xy(x,y):return f'{x:.4f} {y:.4f}'
catalog={
'560':('0603WAF5600T5E','C23204','UNI-ROYAL','R0603'),
'4k7':('0603WAF4701T5E','C23162','UNI-ROYAL','R0603'),
'npn':('2SC3356','C193010','Guangdong Hottech','SOT23_RF'),
'47':('0603WAF470JT5E','C23182','UNI-ROYAL','R0603'),
'390':('0603WAF3900T5E','C23151','UNI-ROYAL','R0603'),
'27nH':('LQW18AN27NJ00D','C98072','Murata','L0603'),
'1R':('0603WAF100KT5E','C22936','UNI-ROYAL','R0603'),
'18':('0603WAF180JT5E','C22830','UNI-ROYAL','R0603'),
'6p8':('0603CG6R8C500NT','C1679','FH','C0603'),
'5R1':('0603WAF510KT5E','C25197','UNI-ROYAL','R0603'),
'3k9':('0603WAF3901T5E','C23018','UNI-ROYAL','R0603'),
'27p':('0603CG270J500NT','C92670','FH','C0603'),
'82nH':('LQW18AN82NG00D','C98085','Murata','L0603'),
'10':('0603WAF100JT5E','C22859','UNI-ROYAL','R0603_RF'),
'1500':('0603WAF1501T5E','C22843','UNI-ROYAL','R0603'),
'15':('0603WAF150JT5E','C22810','UNI-ROYAL','R0603'),
'22':('0603WAF220JT5E','C23345','UNI-ROYAL','R0603'),
'820':('0603WAF8200T5E','C23253','UNI-ROYAL','R0603'),
'33p':('CL10C330JB8NNNC','C1663','Samsung','C0603'),
'ldo':('TPS7A0225PDBVR','C1693617','Texas Instruments','SOT23_5'),
'220':('0603WAF2200T5E','C22962','UNI-ROYAL','R0603'),
'MSK12C02':('MSK12C02','C431540','SHOU HAN','SW_MSK12C02'),
'gate':('SN74LVC1G132DBVR','C403723','Texas Instruments','SOT23_5'),
'clip':('3034TR','C5213768','Keystone','CR2032_3034TR'),
'lemo':('EPL.00.250.NTN','C3195418','LEMO','J1_EDGE_EPL'),
'sma':('BWSMA-KE-P001','C496550','BAT WIRELESS','J1_EDGE_EPL'),
'100k':('0603WAF1003T5E','C25803','UNI-ROYAL','R0603'),
'and2':('SN74LVC1G08DCKR','C7832','Texas Instruments','SC70_5'),
'1k':('0603WAF1001T5E','C21190','UNI-ROYAL','R0603'),
'22k':('0603WAF2202T5E','C31850','UNI-ROYAL','R0603'),
'1p':('0603CG1R0C500NT','C37117','FH','C0603'),
'330':('0603WAF3300T5E','C23138','UNI-ROYAL','R0603'),
'180':('0603WAF1800T5E','C22828','UNI-ROYAL','R0603'),
'120':('0603WAF1200T5E','C22787','UNI-ROYAL','R0603'),
'22p':('CL10C220JB8NNNC','C1653','Samsung','C0603'),
'10p':('CL10C100JB8NNNC','C1634','Samsung','C0603'),
'3p9':('0603CG3R9C500NT','C1662','FH','C0603'),
'18p':('CL10C180JB8NNNC','C1647','Samsung','C0603'),
'1n':('CC0603JRNPO9BN102','C106246','YAGEO','C0603'),
'100n':('CC0603KRX7R9BB104','C14663','YAGEO','C0603'),
'4n7':('0603B472K500NT','C53987','FH','C0603'),
'10u':('CL21A106KAYNNNE','C15850','Samsung','C0805')}
if SMA_ONLY:
    catalog['sma']=(*catalog['sma'][:3],'BWSMA_KE_P001')
# SHIELD is regulated positive and coax reference. VEE is battery negative.
P='SHIELD'
N='VEE'
# key, nets in pad order, center x/y, counterclockwise rotation
parts={
'U1':('gate',['TIME','EN',N,'CLK',P],24.8,10.5,0),
'U2':('gate',[P,'DELAY',N,'INV',P],17.8,6.5,0),
'U3':('and2',['INV','CLK',N,'LOGIC',P],18.5,14.15,0),
'R1':('100k',['CLK','TIME'],24.8,5.7,0),
'C1':('1n',['TIME',N],28.25,8.65,-90),
'R2':('1k',['CLK','DELAY'],18.95,10.6,90),
'C2':('22p',['DELAY',N],20.75,7.35,-90),
'R3':('100k',['OUT',N],3.45,17.45,-90),
'R4':('100k',['OUT','EN'],7.4,18.85,0),
'C6':('1n',['EN',N],27.5,17.5,180),
'L2':('27nH',['MATCH','MID'],10.2,12.4,0),
'R6':('22k',['MATCH',P],7.75,14.5,-90),
'C7':('4n7',['OUT','MATCH'],6.85,12.4,0),
'C3':('100n',[P,N],24.75,7.65,0),
'C4':('100n',[P,N],17.8,3.7,0),
'C5':('100n',[P,N],13.45,7.18,0),
'C8':('10u',[P,N],22.30,22.7,90),
'C9':('10p',['MATCH',P],8.5,10.3,90),
'R7':('22k',['PIN',P],9.87,10.1,90),
'C10':('27p',['AC','DRV'],10.2,16.8,0),
'R9':('22',['PIN','DRV'],13.61,14.23,-90),
'R10':('1k',['AC','MID'],10.2,13.75,0),
'C12':('10p',['MID',P],12.32,14.15,-90),
'SW1':('MSK12C02',['VIN','BAT_P','unconnected-(SW1-OFF-Pad3)',P],10.8,23.7,0),
'U4':('ldo',['VIN',N,'VIN',N,P],19.3,22.7,180),
'C14':('10p',[P,'DRV'],11.25,18.5,0),
'L1':('82nH',['AC','MID'],10.2,15.1,0),
'C13':('10u',['VIN',N],16.16,22.7,-90),
'BT1':('clip',['BAT_P',N,'BAT_P'],17.9,12.25,0),
'Q1':('npn',['BASE',N,'PIN'],13.85,11.06,0),
'R12':('3k9',[P,'BASE'],13.95,8.78,0),
'R11':('560',['BASE','LOGIC'],16.2,12.36,-90),
'C15':('100n',[P,N],18.35,16.45,0),
'J1':('sma',[P,P,P,P,'OUT'],3.5,12.4,180)}
holes=[(x,y) for x in (1.8,28.15) for y in (2.4,23.1)]
# Retain reference coordinates from Rev A for tracks. Extend the leading edge.
front=.6
parts={r:(k,ns,round(x+front-(1.4 if x>=23 else 0),4),y,a) for r,(k,ns,x,y,a) in parts.items()}
holes=[(round(x+front,4),y) for x,y in holes]
def source(k):
    if k=='lemo': return 'https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf'
    return 'https://jlcpcb.com/partdetail/'+catalog[k][1]
nets=['']+sorted({n for k,ns,*_ in parts.values() for n in ns})
number=nets.index
def value(k):
    return {'npn':'2SC3356','ldo':'TPS7A0225','and2':'74LVC1G08','gate':'74LVC1G132','clip':'CR2032 / 3034TR','sma':'BWSMA-KE-P001' if SMA_ONLY else 'SMA / LEMO 00','lemo':'LEMO 00 / FIT ONE'}.get(k,k.replace('_DNP',''))
def padlist(fp):
    # Pad geometry as mounted. No paste on bare battery terminal or hand-soldered connector.
    if fp=='SW_MSK12C02':
        return [(x,-1.95,.6,1.3,'B',True) for x in (2.25,-.75,-2.25)]+[(x,y,1.05,.7,'B',True) for x in (-3.675,3.675) for y in (-1.1,1.1)]
    if fp=='SOT23_RF':return [(1,-.95,1,.65,'B',True),(1,.95,1,.65,'B',True),(-1,0,1,.65,'B',True)]
    if fp=='SC70_5':
        return [(.8375,y,1.025,.35,'B',True) for y in (-.65,0,.65)]+[(-.8375,y,1.025,.35,'B',True) for y in (.65,-.65)]
    if fp=='SOT23_5':
        return [(1.3,y,1.1,.6,'B',True) for y in (-.95,0,.95)]+[(-1.3,y,1.1,.6,'B',True) for y in (.95,-.95)]
    if fp=='CR2032_3034TR':
        return [(0,-10.985,5.8,1.8,'F',True),(0,0,5,5,'F',False),(0,10.985,5.8,1.8,'F',True)]
    if fp=='BWSMA_KE_P001':return []
    if fp=='J1_EDGE_EPL':
        return [(x,y,1.6,1.6,'F',False) for x,y in [(-2.54,2.54),(-2.54,-2.54),(2.54,-2.54),(2.54,2.54),(0,0)]]
    # Murata JELF243A-0024Y-01 sec 11.1: gap .70, overall 2.00, width .90 mm
    if fp in ('R0603_RF','L0603'):
        return [(x,0,.65,.90,'B',True) for x in (-.675,.675)]
    a,w,h=(1,1,1.35) if fp=='C0805' else (.85,.9,.95)
    return [(x,0,w,h,'B',True) for x in (-a,a)]

parts['R9']=('47',*parts['R9'][1:])
dual=(ROOT/'dual.flag').exists()
dnp=set() if dual else {'C14','R10'}
if not dual:
    for ref,k in dict(L2='10',R6='3k9',R9='47',C9='6p8',C12='1p').items():
        parts[ref]=(k,*parts[ref][1:])

    for ref in dnp:
        k=parts[ref][0]
        catalog[k+'_DNP']=(*catalog[k][:3],catalog[k][3]+'_DNP')
        parts[ref]=(k+'_DNP',*parts[ref][1:])
