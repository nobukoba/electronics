"""KiCad 10 Python. Generated files are drafts. Run in a copy before editing."""
import pcbnew as k, csv, uuid, zipfile, re, os
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parents[1]
os.chdir(base)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sg32/reva/'+s))
def export(path,headers,rows):
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow([v.replace('_',' ') for v in headers.split()]);w.writerows(rows)
pkg=Path('design/balls.csv')
if not pkg.exists():
    z=zipfile.ZipFile('../spartan7/work/s7all.zip')
    data=z.read(next(n for n in z.namelist() if n.lower().endswith('xc7s15ftgb196pkg.txt'))).decode('ascii')
    export(pkg,'pad function',[s.split()[:2] for s in data.splitlines() if re.match(r'^\s*[A-HJ-NP]\d+\s',s)])
balls={r['pad']:r['function'] for r in csv.DictReader(pkg.open())}
assert len(balls)==196
P={}
def add(r,v,f,x,y,n,code='',a=0,names=None):
    if isinstance(n,str):n=n.split()
    if isinstance(n,list):n={str(i+1):u for i,u in enumerate(n)}
    if isinstance(names,str):names={str(i+1):u for i,u in enumerate(names.split())}
    assert r not in P
    P[r]=(v,f,x,y,n,code,a,names or {})
rail=dict(VCCINT='1V0',VCCBRAM='1V0',VCCAUX='1V8',GND='GND',DXP_0='GND',DXN_0='GND',M0_0='2V5',M1_0='GND',M2_0='GND',CFGBVS_0='2V5')
for j in 'TCK TDO TDI TMS DONE PROGRAM_B INIT_B CCLK'.split():rail[j+'_0']=j
u={p:('2V5' if f.startswith('VCCO') else rail.get(f,'-')) for p,f in balls.items()}
for row in csv.DictReader(open('../spartan7/reserved.csv')):
    assert balls[row['pin']]==row['function']
    u[row['pin']]={'CFGBVS':'2V5','rx_future':'UART_TO_FPGA','tx_future':'UART_FROM_FPGA'}.get(row['role'],row['role'])
kel=['GND']*4
for row in csv.DictReader(open('../spartan7/pinout.csv')):
    for pn in 'PN':
        p=row[pn];assert u[p]=='-' and balls[p]==row[pn+'_function']
        u[p]='CH%02d_%s'%(int(row['ch']),pn);kel.append(u[p])
assert len(set(kel[4:]))==64
add('U1','XC7S15-2FTGB196C','Package_BGA:Xilinx_FTGB196',45,33,u,'C1521909',names=balls)
add('J1','8831E-068-170L-F','SG32:KEL_8831E_068',45,65.5,kel)
add('J2','USB4105-GF-A','SG32:USB4105_SG32',29.5,3.675,{**{side+str(i):n for side in 'AB' for i,n in zip([1,4,5,6,7,8,9,12],['GND','VBUS','CC'+side,'USB_P','USB_N','-','VBUS','GND'])},'SH':'GND'},'C3020560',180)
add('J3','PJ-102AH','SG32:PJ-102AH_Rear',12.5,4.2,'RAW5 GND -','C3096093',0,'CENTER SLEEVE SHUNT')
# FT2232HL. ADBUS0..3 are TCK/TDI/TDO/TMS, UART B is independent.
ft_names=('GND OSCI OSCO VPHY GND REF DM DP VPLL AGND GND VCORE TEST RESET_B GND ADBUS0 '
          'ADBUS1 ADBUS2 ADBUS3 VCCIO ADBUS4 ADBUS5 ADBUS6 ADBUS7 GND ACBUS0 ACBUS1 ACBUS2 ACBUS3 ACBUS4 VCCIO ACBUS5 '
          'ACBUS6 ACBUS7 GND SUSPEND_B VCORE BDBUS0 BDBUS1 BDBUS2 BDBUS3 VCCIO BDBUS4 BDBUS5 BDBUS6 BDBUS7 GND BCBUS0 '
          'VREGOUT VREGIN GND BCBUS1 BCBUS2 BCBUS3 BCBUS4 VCCIO BCBUS5 BCBUS6 BCBUS7 PWREN_B EEDATA EECLK EECS VCORE')
ft_map=dict(GND='GND',AGND='GND',TEST='GND',OSCI='XI',OSCO='XO',VPHY='VPHY',VPLL='VPLL',REF='REF12K',DM='USB_N',DP='USB_P',
            VCORE='FT1V8',VREGOUT='FT1V8',VREGIN='USB3V3',VCCIO='USB3V3',RESET_B='FT_RST_B',ADBUS0='FT_TCK',ADBUS1='FT_TDI',
            ADBUS2='FT_TDO',ADBUS3='FT_TMS',BDBUS0='FT_TX',BDBUS1='FT_RX',PWREN_B='PWREN_B',EEDATA='EE_DI',EECLK='EE_CLK',EECS='EE_CS')
add('U2','FT2232HL-REEL','Package_QFP:LQFP-64_10x10mm_P0.5mm',29,19.9,[ft_map.get(t,'-') for t in ft_names.split()],'C27882',-90,ft_names)
add('D1','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',29.5,10.65,'USB_N GND USB_P USB_P VBUS USB_N','C7519',-90)
add('U3','MX25V8035FM1ITR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',56,18,'FCS_B D01 D02 GND D00 CCLK D03 2V5','C2803050',0,'CS_B SO WP_B GND SI CLK HOLD_B VCC')
add('Y1','1532H-125.000KWVDTSL','SG32:HCI_1532H',62,32,'2V5 GND OSC 2V5','C20623112',180,'OE GND OUT VDD')
codes={'12k':'C22790','2k2':'C4190','18p':'C1647','22k1':'C1730883','47k5':'C2845143','6k65':'C3016441','31k6':'C325743','1k':'C21190','4k7':'C23162','33':'C23140','330':'C23138','22u':'C307529','5k1':'C23186','4u7':'C19666','1u':'C15849','10u':'C19702','20k':'C4184','10k':'C25804','100n':'C14663'}
cnt=Counter()
def rc(t,v,x,y,n,m='GND',a=0):
    cnt[t]+=1;size='0805_2012' if v=='22u' else '0603_1608'
    add(t+str(cnt[t]),v,('Resistor' if t=='R' else 'Capacitor')+'_SMD:'+t+'_'+size+'Metric',x,y,[n,m],codes.get(v,''),a)
def R(*p):rc('R',*p)
def C(*p):rc('C',*p)
R('5k1',22.5,4,'CCB','GND',180);R('5k1',37,4,'CCA')
R('12k',26,10,'REF12K');R('10k',22,14,'FT_RST_B','USB3V3');R('10k',50.5,18,'PWREN_B','USB3V3')
for i,(v,n) in enumerate([('100n','USB3V3'),('100n','FT1V8'),('4u7','FT1V8'),('100n','USB3V3'),('1u','USB3V3')]):C(v,20.5,16+2*i,n)
C('100n',61.5,21,'2V5');C('100n',61,28,'2V5')
R('33',58,33,'OSC','ref125',180)
for i,n in enumerate(['FCS_B','D02','D03','PUDC_B']):R('4k7',52+i*3,12,'2V5',n,90)
for i,n in enumerate(['PROGRAM_B','INIT_B','DONE','arm','gap2','TCK','TMS','TDI']):
    xx,yy={'TCK':(27,35.2),'TMS':(26.6,48.6),'TDI':(26,44.1)}.get(n,(66,18+i*2))
    R('330' if i==2 else '4k7',xx,yy,n,'GND' if i in [3,4,5] else '2V5')
for i,n in enumerate('2V5 GND TCK TMS TDI TDO PROGRAM_B INIT_B DONE arm gap2 1V0 1V8 EXT5'.split()):
    xx,yy=[(19,46.5),(21.54,46.5),(24.08,46.5),(26.62,46.5),(29.16,46.5),(26.6,39.2)][i] if i<6 else (73+2.54*((i-6)%6),20+3*((i-6)//6))
    add('TP'+str(i+1),n,'SG32:TP1mm_SG32',xx,yy,[n])
for i,(n,hi,en) in enumerate([('1V0','6k65','EXT5'),('1V8','20k','PG1'),('2V5','31k6','PG2')]):
    y=17+14*i;sw='SW'+str(i+1);fb='FB'+str(i+1);pg='PG'+str(i+1)
    add('U'+str(4+i),'TLV62569PDDCR','Package_TO_SOT_SMD:SOT-23-6',11,y,[en,'GND',sw,'EXT5',pg if i<2 else '-',fb],'C398365',0,'EN GND SW VIN PG FB')
    add('L'+str(i+1),'CKCS4030-1uH/N','Inductor_SMD:L_Cenker_CKCS4030',9,y+5,[sw,n],'C5291823')
    C('10u',15,y+1,'EXT5');C('22u',13.5,y+5,n)
    R(hi,15,y-3,fb,n);R('10k',11,y-3,'GND',fb)
    if i<2:R('10k',6,y+(.22 if i==0 else 0),pg,'EXT5' if i==0 else '1V8')
for i,n in enumerate(['1V0']*8+['1V8']*4+['2V5']*8):
    j=i%5;x,y=[(35,27+j*3),(39+j*3,43),(39+j*3,23),(55,27+j*3)][i//5]
    C('100n',x,y,n,'GND',90 if 5<=i<15 else 0)
for i,n in enumerate(['1V0','1V8','2V5']):
    C('10u',30.4,28+i*5,n);C('1u',30.4,30+i*5,n)
# FTDI configuration storage, two independent rails and powered-off isolation.
add('U7','93LC56BT-I/SN','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',44.5,15,'EE_CS EE_CLK EE_DI EE_DO GND - - USB3V3','C6164',0,'CS CLK DI DO VSS NC NC VCC')
add('U10','AP2112K-3.3TRG1','Package_TO_SOT_SMD:SOT-23-5',21,9,'VBUS GND VBUS - USB3V3','C23380830',0,'VIN GND EN NC OUT')
add('Y2','X322512MOB4SI','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',37,9.4,'XI GND XO GND','C70565',0,'XI GND XO GND')
lv='Package_SO:TSSOP-16_4.4x5mm_P0.65mm'
pins_lv='VCCA DIR1 DIR2 1A1 1A2 2A1 2A2 GND GND 2B2 2B1 1B2 1B1 OE2_B OE1_B VCCB'
add('U8','SN74AVC4T245PWR',lv,21,30,'USB3V3 USB3V3 USB3V3 FT_TCK FT_TDI FT_TMS FT_TX GND GND UART_TO_FPGA TMS TDI TCK_SRC BUF_OE_B BUF_OE_B 2V5','C81461',0,pins_lv)
add('U9','SN74AVC4T245PWR',lv,21,39,'USB3V3 GND GND FT_TDO FT_RX - - GND GND GND GND UART_FROM_FPGA TDO USB3V3 BUF_OE_B 2V5','C81461',0,pins_lv)
for i,v in enumerate(['VPHY','VPLL']):
    add('FB'+str(i+1),'GZ1608D601TF','Inductor_SMD:L_0603_1608Metric',38,12+2*i,['USB3V3',v],'C1002')
R('2k2',43,19,'EE_DI','EE_DO');R('10k',47,19,'EE_DI','USB3V3');R('10k',43,10,'EE_CS')
R('10k',47,10,'EE_CLK');R('33',23,34.5,'TCK_SRC','TCK')
R('1k',36,44,'PWREN_B','BUF_OE_B');R('10k',19,34.5,'BUF_OE_B','USB3V3')
R('10k',32.6,31.5,'UART_TO_FPGA','2V5');R('10k',31,42.6,'UART_FROM_FPGA','2V5')
C('1u',21,5.8,'VBUS');C('1u',19,12,'USB3V3')
C('18p',37.5,6.5,'XI');C('18p',40.9,8.1,'XO')
C('100n',50,15,'USB3V3')
for x,y,n in [(38,16,'VPHY'),(38,18,'VPLL'),(38,20,'FT1V8'),(35.6,46,'USB3V3'),(26.6,29.4,'USB3V3'),(24,12.3,'FT1V8'),(26.6,27.65,'USB3V3'),(32,46,'USB3V3'),(19,25.7,'USB3V3'),(26.6,31.2,'2V5'),(20,43,'USB3V3'),(27,37,'2V5')]:
    C('100n',x,y,n)
C('1u',40,5,'VPHY');C('1u',44,5,'VPLL')
# UG483 Table 2-1, combined rails. Population pending regulator review.
codes.update({'100u':'C49066','47u':'C5189825','470n':'C86019'})
for i in [*range(14,34),38,39]:
    r='C'+str(i)
    _,f,x,y,ns,_,a,l=P[r]
    v='4u7' if i in (14,17,20,22,26,29,32,38) else '470n'
    P[r]=(v,f,x,y,ns,codes[v],a,l)
bulk_and_io=[
    ('1V0', '100u', 45.0, 46.35, 0),
    ('1V0', '47u', 40.05, 46.35, 0),
    ('1V8', '47u', 54.3, 44.8, 0),
    ('2V5', '47u', 43.7, 50.8, 0),
    ('2V5', '4u7', 56.05, 22.5, 180),
    ('2V5', '4u7', 39.6, 50.1, 0),
    ('2V5', '470n', 27.15, 39.25, 0),
    ('2V5', '470n', 36.35, 50.1, 0),
    ('2V5', '470n', 29.85, 50.1, 0),
    ('2V5', '470n', 27.15, 37.5, 180),
    ('2V5', '470n', 33.1, 50.1, 0),
    ('2V5', '470n', 23.9, 39.25, 0),
]
for i,(n,v,x,y,a) in enumerate(bulk_and_io,59):
    size='1210_3225' if i<=62 else '0603_1608'
    add('C'+str(i),v,'Capacitor_SMD:C_'+size+'Metric',x,y,[n,'GND'],codes[v],a)
add('L4','CKCS4030-1uH/N','Inductor_SMD:L_Cenker_CKCS4030',4.85,14.05,'SOFT5 EXT5','C5291823',180)
add('C71','1u','Capacitor_SMD:C_0603_1608Metric',4,7.35,'RAW5 GND','C15849',180)
add('U11','TPS22810DBVR','Package_TO_SOT_SMD:SOT-23-6',3.94,9.94,'RAW5 GND START CT - SOFT5','C205990',180,'VIN GND EN CT QOD VOUT')
add('C73','10n','Capacitor_SMD:C_0603_1608Metric',1.02,8.4,'CT GND','C57112',90)
add('R37','10k','Resistor_SMD:R_0603_1608Metric',1.03,11.7,'RAW5 START','C25804',-90)
add('C74','1u','Capacitor_SMD:C_0603_1608Metric',1.2,14.9,'START GND','C15849',-90)
add('R36','0R22','Resistor_SMD:R_0603_1608Metric',2,20.9,'EXT5 DAMP','C20686',-90)
add('C72','22u','Capacitor_SMD:C_0805_2012Metric',2,24.3,'DAMP GND','C307529',-90)
for i,(x,y) in enumerate([(4,4),(86,4),(86,68),(4,68)]):add('H'+str(i+1),'M2','MountingHole:MountingHole_2.2mm_M2',x,y,{})
export('schematics/connections.csv','ref pad function net',((r,p,l.get(p,p),n) for r,(_,_,_,_,ns,_,_,l) in P.items() for p,n in ns.items()))
# Keep the FTDI level shifters clear of the dense horizontal LVDS fanout.
moved=dict(U8=(51,5.6),U9=(64,5.6),R31=(56.7,5),R33=(57.2,7.4),R16=(58,9.4),
           R17=(66,11),R18=(66,13),R34=(66,15),R35=(71,14),R32=(58,2.5),
           C48=(35,41.8),C49=(23,28),C51=(26.6,28),C52=(31,42),
           C53=(48,1.6),C54=(54,1.6),C55=(61,1.6),C56=(67,1.6),
           TP12=(12.5,24.5),TP13=(12.5,38.5),TP14=(2,18))
moved.update({'TP'+str(i+1):(70+2.54*i,10) for i in range(6)})
for ref,(x,y) in moved.items():
    P[ref]=(*P[ref][:2],x,y,*P[ref][4:])
# BOM-only change. Nominal values, netlist, Gerber and placement are unchanged.
precision={'R19':'C861536','R20':'C190610','R22':'C723637','R23':'C190610','R25':'C705766','R26':'C190610'}
groups={}
for r,(v,f,x,y,ns,c,a,l) in P.items():
    if r in precision:v+=' 0.1%';c=precision[r]
    if not r.startswith(('TP','H')):groups.setdefault((v,f,c),[]).append(r)
export('assembly/BOM-A-DRAFT.csv','Comment Designator Footprint LCSC_Part_#',((v,','.join(rs),f,c) for (v,f,c),rs in groups.items()))

lib=Path('pcb/SG32.pretty');lib.mkdir(exist_ok=True)
def line(x,y,X,Y,layer='F.SilkS'):
    return f'(fp_line (start {x} {y})(end {X} {Y})(stroke(width 0.15)(type solid))(layer "{layer}"))'
# Same Sky PJ-102AH p.2, component view facing the rear edge.
# Footprint origin at plastic body centre. Three plated 2.00 x 1.00 mm slots.
jack='(footprint "PJ-102AH_Rear" (version 20240108)(generator pcbnew)(layer "F.Cu")(attr through_hole)'
for pin,x,y,w,h in [(1,0,6.5,2,1),(2,0,.5,2,1),(3,-4.7,3.5,1,2)]:
    shape='rect' if pin==1 else 'oval'
    jack+=f'(pad "{pin}" thru_hole {shape} (at {x} {y})(size {w+1} {h+1})(drill oval {w} {h})(layers "*.Cu" "*.Mask"))'
for layer,l,t,r,bottom in [('F.Fab',-4.5,-7.2,4.5,7.2)]:
    jack+=line(l,t,r,t,layer)+line(r,t,r,bottom,layer)+line(r,bottom,l,bottom,layer)+line(l,bottom,l,t,layer)
# Maintain 0.5 mm around the body and protruding shunt pad.
outline=[(-5,-7.7),(5,-7.7),(5,8.2),(-5,8.2),(-5,5.5),(-6.2,5.5),(-6.2,1.5),(-5,1.5),(-5,-7.7)]
for start,end in zip(outline,outline[1:]):jack+=line(*start,*end,'F.CrtYd')
jack+=line(-4.65,-3.5,-4.65,1.5)+line(-4.65,5.5,-4.65,7.4)+line(4.65,-3.5,4.65,7.4)
jack+=line(-4.65,7.4,-1.8,7.4)+line(1.8,7.4,4.65,7.4)
(lib/'PJ-102AH_Rear.kicad_mod').write_text(jack+')',encoding='utf8')
# HCI 1532H-125.000KWVDTSL drawing p.3. Pin 1 is bottom left before rotation.
osc='(footprint "HCI_1532H" (version 20240108)(generator pcbnew)(layer "F.Cu")(attr smd)'
for pin,x,y in [(1,-1.1,.85),(2,1.1,.85),(3,1.1,-.85),(4,-1.1,-.85)]:
    osc+=f'(pad "{pin}" smd rect (at {x} {y})(size 1.3 1.2)(layers "F.Cu" "F.Paste" "F.Mask"))'
for w,h,l in [(1.6,1.25,'F.Fab'),(2,1.7,'F.CrtYd')]:
    osc+=line(-w,-h,w,-h,l)+line(w,-h,w,h,l)+line(w,h,-w,h,l)+line(-w,h,-w,-h,l)
osc+=line(-1.65,1.72,-.95,1.72)
(lib/'HCI_1532H.kicad_mod').write_text(osc+')')
mod='(footprint "KEL_8831E_068" (version 20240108)(generator pcbnew)(layer "F.Cu")(attr through_hole)'
for i in range(68):
    col=i//2;x=20.955-1.27*col;y=-3.81+1.905*(col%2)+3.81*(i%2)
    mod+=f'(pad "{i+1}" thru_hole {"rect" if i==0 else "circle"} (at {x:.3f} {y:.3f})(size 1.3 1.3)(drill 0.9)(layers "*.Cu" "*.Mask"))'
for x in [-26.67,26.67]:mod+=f'(pad "" np_thru_hole circle (at {x} 0)(size 2.3 2.3)(drill 2.3)(layers "*.Cu" "*.Mask"))'
for w,t,b,la in [(29.155,-4.8,12.6,'F.Fab'),(29.655,-5.3,13.1,'F.CrtYd'),(29.155,-4.8,5.9,'F.SilkS')]:
    mod+=line(-w,t,w,t,la)+line(-w,t,-w,b,la)+line(w,t,w,b,la)+line(-w,b,w,b,la)
(lib/'KEL_8831E_068.kicad_mod').write_text(mod+line(20,-5.2,22,-5.2)+')')
# Derived from the KiCad 10 library (CC BY-SA 4.0 with library exception).
key='USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal'
usb=(Path(k.__file__).parents[3]/'share/kicad/footprints/Connector_USB.pretty'/(key+'.kicad_mod')).read_text(encoding='utf8')
usb=usb.replace('(footprint "'+key+'"','(footprint "USB4105_SG32"')
usb,count=re.subn(r'(\(pad "(?:A1|B1|A12|B12)" smd roundrect\s+\(at -?3\.2 )-3\.68\)',r'\g<1>-3.76)',usb)
assert count==4
# GCT 0.60 +/-0.05. Keep >=0.20 copper all round.
assert usb.count('(drill oval 0.6 ')==4
usb=usb.replace('(drill oval 0.6 ','(drill oval 0.62 ').replace('(size 1 2.1)','(size 1.02 2.1)').replace('(size 1 1.8)','(size 1.02 1.8)')
(lib/'USB4105_SG32.kicad_mod').write_text(usb,encoding='utf8')
for dr in ['pcb','schematics']:
    Path(dr+'/fp-lib-table').write_text('(fp_lib_table\n (version 7)\n'+''.join('(lib (name "'+cat+'") (type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/'+cat+'.pretty")(options "")(descr ""))' for cat in sorted({part[1].split(':')[0] for part in P.values()}-{'SG32'}))+'(lib (name "SG32")(type "KiCad")(uri "${KIPRJMOD}/../pcb/SG32.pretty")(options "")(descr "SG32 local")))')
board=k.BOARD();board.SetCopperLayerCount(6)
def pt(x,y):return k.VECTOR2I(k.FromMM(x+100),k.FromMM(y+60))
board.GetDesignSettings().SetAuxOrigin(pt(0,72))
def segment(x,y,X,Y):
    s=k.PCB_SHAPE(board);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(k.Edge_Cuts);s.SetWidth(k.FromMM(.05));s.SetStart(pt(x,y));s.SetEnd(pt(X,Y));board.Add(s)
for e in [(0,0,90,0),(90,0,90,72),(90,72,0,72),(0,72,0,0)]:segment(*e)
nets={};fps={}
cache={}
for r,(v,f,x,y,ns,c,a,l) in P.items():
    cat,key=f.split(':'); folder=lib if cat=='SG32' else Path(k.__file__).parents[3]/'share/kicad/footprints'/(cat+'.pretty')
    if f not in cache:cache[f]=k.FootprintLoad(str(folder.resolve()),key)
    fp=k.Cast_to_FOOTPRINT(cache[f].Duplicate(False));assert fp,f
    fp.SetFPID(k.LIB_ID(cat,key));fp.SetReference(r);fp.SetValue(v)
    fp.Reference().SetLayer(k.F_Fab);fp.Value().SetVisible(False)
    fp.SetPosition(pt(x,y));fp.SetOrientationDegrees(a)
    path=k.KIID_PATH();path.append(k.KIID(uid('root')));path.append(k.KIID(uid(r)));fp.SetPath(path)
    board.Add(fp);fps[r]=fp
    pads={p.GetNumber() for p in fp.Pads() if p.GetNumber()}
    assert pads==set(ns),(r,pads^set(ns))
    for pad in fp.Pads():
        n=ns.get(pad.GetNumber(),'-')
        if n=='-':continue
        if n not in nets:
            nets[n]=k.NETINFO_ITEM(board,'/'+n);board.Add(nets[n])
        pad.SetNet(nets[n])
def track(r,p,s,q,w):
    start,end=[fps[t].FindPadByNumber(str(j)) for t,j in [(r,p),(s,q)]]
    assert start.GetNetCode()==end.GetNetCode()!=0
    t=k.PCB_TRACK(board);t.SetLayer(k.F_Cu);t.SetWidth(k.FromMM(w));t.SetStart(start.GetPosition());t.SetEnd(end.GetPosition());t.SetNet(start.GetNet());board.Add(t)
for i in range(3):
    track('U'+str(4+i),4,'C'+str(8+2*i),1,.45)
    track('L'+str(i+1),2,'C'+str(9+2*i),1,.6)
    track('U'+str(4+i),3,'L'+str(i+1),1,.45)
    track('U'+str(4+i),6,'R'+str(19+3*i),1,.2)
    track('R'+str(19+3*i),1,'R'+str(20+3*i),2,.2)
track('R6',1,'Y1',3,.2)
# Type-C reversible contacts tied at J2, pass ESD pads on the way to FTDI.
def path_track(ref,pin,coords,w=.15):
    pad=fps[ref].FindPadByNumber(pin)
    a=pad.GetPosition()
    for x,y in coords:
        end=pt(x,y)
        t=k.PCB_TRACK(board);t.SetLayer(k.F_Cu);t.SetNet(pad.GetNet());t.SetWidth(k.FromMM(w));t.SetStart(a);t.SetEnd(end);board.Add(t)
        a=end
path_track('J2','A5',[(30.75,5.8),(32.05,4.5),(35.675,4.5),(36.175,4)])
path_track('J2','B5',[(27.75,5.8),(26.45,4.5),(23.825,4.5),(23.325,4)])
path_track('J2','A6',[(29.75,6.54),(29.55,6.34),(28.95,6.34),(28.75,6.54),(28.75,7.355)])
path_track('J2','A7',[(29.25,8.16),(29.45,8.36),(30.05,8.36),(30.25,8.16),(30.25,7.355)])
for pin,x,s in [('B6',28.75,-1),('B7',30.25,1)]:
    a=x+.20*s;z=29.5+.25*s
    path_track('J2',pin,[(x,8.36),(a,8.56),(a,9.5125),(a,11.7875),(a,12.5),(z,13.2),(z,14.225)])
for i in [k.In1_Cu,k.In2_Cu,k.In4_Cu]:
    zone=k.ZONE(board);zone.SetLayer(i);zone.SetNet(nets['GND']);zone.SetLocalClearance(k.FromMM(.215));zone.SetMinThickness(k.FromMM(.15))
    for x,y in [(.35,.35),(89.65,.35),(89.65,71.65),(.35,71.65)]:zone.AppendCorner(pt(x,y),-1)
    board.Add(zone)
for txt,x,y in [('SG32   REV A   Q18',76,6.5),('5V +',14,1.5),('USB JTAG',40,2),('1',66,58.5),('J1   KEL 68   HAND',45,58),('TEST',78,17)]:
    t=k.PCB_TEXT(board);t.SetText(txt);t.SetPosition(pt(x,y));t.SetLayer(k.F_SilkS);t.SetTextSize(k.VECTOR2I(900000,900000));t.SetTextThickness(165000);board.Add(t)
from route import route
route(board,fps,nets,pt)
import json
def xy(v):return round(k.ToMM(v.x)-100,6),round(k.ToMM(v.y)-60,6)
if os.environ.get('SG32_EXPORT'):
    pads=[]
    for r,f in fps.items():
        for p in f.Pads():
            box=p.GetBoundingBox()
            pads.append([r,p.GetNumber(),p.GetNetname().lstrip('/'),*xy(p.GetPosition()),k.ToMM(box.GetWidth())/2,k.ToMM(box.GetHeight())/2,'circle' if p.GetShape()==k.PAD_SHAPE_CIRCLE else 'rect'])
    tracks=[]
    for t in board.GetTracks():
        via=isinstance(t,k.PCB_VIA)
        tracks.append([t.GetNetname().lstrip('/'),*xy(t.GetStart()),*xy(t.GetEnd()),'via' if via else {k.F_Cu:0,k.B_Cu:1}.get(t.GetLayer(),2),k.ToMM(t.GetWidth(k.F_Cu) if via else t.GetWidth())/2])
    Path('design/copper.json').write_text(json.dumps(dict(pads=pads,tracks=tracks)))
    raise SystemExit(0)
# QUOTE-06: remove zigzags at FB2 and U2, clear the new Y1 pads, centre PG2.
def refined_routes(paths):
    def replace_route(net,a,b,pts,r):
        i=next(i for i,t in enumerate(paths) if t[0]==net and t[1:3]==a and t[5]==0)
        j=next(j for j in range(i,len(paths)) if paths[j][0]==net and paths[j][3:5]==b)
        assert all(t[0]==net and t[5]==0 for t in paths[i:j+1])
        assert all(m[3:5]==n[1:3] for m,n in zip(paths[i:j],paths[i+1:j+1]))
        poly=[a,*pts,b]
        paths[i:j+1]=[[net,*m,*n,0,r] for m,n in zip(poly,poly[1:])]
    replace_route('VPHY',[38.4,13.2],[37.6,14.8],[(38,13.6),(38,14.4)],.1)
    replace_route('REF12K',[30.25,14.2],[29.8,15.45],[(30.25,15)],.075)
    replace_route('arm',[64.2,33.45],[65.2,24.85],[(64.1,33.35),(64.1,25.95)],.05)
    replace_route('PG2',[11.95,31.2],[8.9,30.3],[(11.275,30.525),(9.125,30.525)],.05)
    replace_route('2V5',[37.9,34.4],[38.7,35.0],[(38.45,34.95),(38.65,34.95)],.05)
    replace_route('1V8',[48.25,34.1],[48.0,34.55],[(48.1,34.25),(48.1,34.45)],.05)
    paths=[t for t in paths if not(t[0]=='EXT5' and t[2]<12)]
    def route(n,pts,layer=0,r=.4):
        paths.extend([n,*a,*b,layer,r] for a,b in zip(pts,pts[1:]))
    def via(n,x,y):paths.append([n,x,y,x,y,'via',.2])
    # USB ground via: maintain copper web to adjacent antipad on all planes.
    for row in paths:
        # Keep R14's return land away from the ARM antipad.
        if row[0]=='arm':
            for i in (1,3):
                if row[i:i+2]==[65.85,23.35]:row[i:i+2]=[65.85,23.10]
        if row[0]=='GND' and row[1:3]==[26.3,8.35]:
            row[1]=26.14
            if row[5]=='via':row[3]=26.14
    route('RAW5',[(12.5,10.7),(6.25,10.7),(5.81,10.89),(5.0775,10.89)],r=.32)
    route('RAW5',[(6.25,10.7),(6.25,8.565),(5.035,7.35),(4.775,7.35)],r=.18)
    route('START',[(5.0775,8.99),(4.04,8.99)],r=.11)
    via('START',4.04,8.99)
    route('START',[(4.04,8.99),(2.03,11),(2.03,13.3)],1,.12)
    via('START',2.03,13.3)
    route('START',[(1.03,12.525),(1.2,14.125)],r=.15)
    route('START',[(1.2,13.3),(2.03,13.3)],r=.12)
    via('RAW5',1.2,10.08)
    route('RAW5',[(1.03,10.875),(1.2,10.08)],r=.15)
    route('RAW5',[(1.2,10.08),(1.82,10.7),(12.5,10.7)],2,.13)
    via('GND',1.2,16.52)
    route('GND',[(1.2,15.675),(1.2,16.52)],r=.16)
    route('GND',[(5.0775,9.94),(3.94,9.94)],r=.14)
    via('GND',3.94,9.94)
    via('GND',2.18,7.35)
    route('GND',[(3.225,7.35),(1.455,7.35),(1.02,7.625)],r=.14)
    route('CT',[(1.02,9.175),(2.3975,9.175),(2.8025,8.99)],r=.12)
    route('SOFT5',[(2.8025,10.89),(3.15,10.89),(4.025,11.765),(5.865,11.765),(6.2,12.1),(6.2,14.05)],r=.20)
    route('EXT5',[(2,18),(2,20.075)])
    route('EXT5',[(3.5,14.05),(3.5,16.2),(2.45,18),(2,18)])
    route('EXT5',[(3.5,14.05),(3.5,12.77),(2.85,12.77)])
    for x in [2.85,3.5]:via('EXT5',x,12.77)
    route('EXT5',[(2.85,12.77),(3.5,12.77),(6.1,12.9),(13.15,12.9),(13.15,18)],1,.5)
    via('EXT5',10.15,12.9)
    route('DAMP',[(2,21.725),(2,23.35)],r=.25)
    route('GND',[(2,25.25),(3.3,25.25)],r=.25)
    via('GND',3.3,25.25)
    return paths
def rail_pt(x,y):
    # Match the absolute 1 um Excellon grid without truncating float sums.
    return k.VECTOR2I(round((100+x)*1e6),round((60+y)*1e6))
for net,x,y,u,v,layer,r in refined_routes(json.loads(Path('design/rails.json').read_text())):
    if layer=='via':
        t=k.PCB_VIA(board);t.SetViaType(k.VIATYPE_THROUGH);t.SetLayerPair(k.F_Cu,k.B_Cu);t.SetPosition(rail_pt(x,y));t.SetWidth(k.FromMM(.4));t.SetDrill(k.FromMM(.2))
    else:
        t=k.PCB_TRACK(board);t.SetLayer([k.F_Cu,k.B_Cu,k.In3_Cu][layer]);t.SetWidth(k.FromMM(2*r));t.SetStart(rail_pt(x,y));t.SetEnd(rail_pt(u,v))
    t.SetNet(nets[net]);board.Add(t)
# QUOTE-03: avoid narrow mask-edge slivers on same-net rail entries.
for t in list(board.GetTracks()):
    if isinstance(t,k.PCB_VIA) or t.GetLayer()!=k.F_Cu: continue
    if t.GetNetname()=='/USB3V3' and xy(t.GetStart())==(22.2,27.3):
        t.SetStart(pt(22.35,27.3))
        extra=k.PCB_TRACK(board);extra.SetLayer(k.F_Cu);extra.SetNet(t.GetNet())
        extra.SetStart(pt(22.2,27.15));extra.SetEnd(pt(22.35,27.3));extra.SetWidth(k.FromMM(.4));board.Add(extra)
    if t.GetNetname()=='/BUF_OE_B' and xy(t.GetStart())==(53.85,4.3):
        t.SetStart(pt(53.85,4.6));t.SetEnd(pt(54.9,4.6))
        extra=k.PCB_TRACK(board);extra.SetLayer(k.F_Cu);extra.SetNet(t.GetNet())
        extra.SetStart(pt(54.9,4.6));extra.SetEnd(pt(55.2,4.3));extra.SetWidth(k.FromMM(.1));board.Add(extra)
        extra=k.PCB_TRACK(board);extra.SetLayer(k.F_Cu);extra.SetNet(t.GetNet())
        extra.SetStart(pt(55.2,4.3));extra.SetEnd(pt(56.3,4.3));extra.SetWidth(k.FromMM(.1));board.Add(extra)
    for get,put in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
        pos=xy(get())
        replacement={
          ('/VBUS',20.2,6.5):(20.2,6.65),
          ('/GND',55.3,23.15):(55.3,23.25),
          ('/USB3V3',20.4,20.8):(20.5,20.8),
          ('/USB3V3',20.4,22.0):(20.5,22.0),
          ('/USB3V3',20.4,22.3):(20.5,22.3),
          ('/2V5',55.55,13.2):(55.4,13.2),

        }.get((t.GetNetname(),*pos))
        if replacement:put(pt(*replacement))
# Increase fabrication margin including BGA escapes. Coordinates relative to top left.
def fab_margin(b):
    for f in b.GetFootprints():
        for a in f.GraphicalItems():
            if a.GetLayer()==k.F_SilkS and isinstance(a,k.PCB_SHAPE) and 0<a.GetWidth()<160000:
                a.SetWidth(160000)
                if f.GetReference().startswith("TP"):a.SetRadius(780000)
    # Shift both knees along their 45-degree tangents, preserving length.
    knees={14:(38.4,1),20:(35.4,-1),21:(34.4,-1),25:(30.4,-1),28:(27.4,-1)}
    shifts={}
    for ch,(y,d) in knees.items():
        for x in ([49.4,52.4] if ch==14 else [38.6 if ch==28 else 39.6,37.6]):
            shifts[(f'/CH{ch}_N',x,y)]=(-d*.012,-.012)
    for y in (32,33.1):shifts[('/CH23_N',37,y)]=(-.012,.012)
    shifts[('/2V5',37.45,39.2)]=(0,-.015)
    for y in (25.7,26.25):shifts[('/GND',32.35,y)]=(-.02,0)
    shifts[('/GND',32.25,25.6)]=(-.02,0)
    for net,x,y,dx,dy in [('ref125',48.75,32.25,1,-1),('TDI',44.75,39.25,1,-1),
                           ('UART_FROM_FPGA',41.25,37.25,-1,-1),('gap2',41.75,38.25,1,-1),
                           ('PROGRAM_B',44.75,36.25,1,-1)]:
        shifts[('/'+net,x,y)]=(dx*.012,dy*.012)
    for xy in [(37.9,34.4),(38.35,34.85)]:shifts[('/2V5',*xy)]=(-.01,.01)
    for t in list(b.GetTracks()):
        n=t.GetNetname()

        if isinstance(t,k.PCB_VIA):
            t.SetWidth(410000)
            continue
        p=t.GetStart()
        start=(round(p.x/1e6-100,6),round(p.y/1e6-60,6))
        for pos,put in [(t.GetStart(),t.SetStart),(t.GetEnd(),t.SetEnd)]:
            key=(n,round(pos.x/1e6-100,6),round(pos.y/1e6-60,6))
            if key in shifts:
                dx,dy=shifts[key];put(rail_pt(key[1]+dx,key[2]+dy))
        if t.GetWidth()==100000:t.SetWidth(105000)
        if (n,*start) in [('/1V0',44.65,29.3),('/2V5',33.4,38.25),('/1V8',42,23.8),('/1V0',38.55,43.15)]:t.SetWidth(475000)
        if n=='/1V8' and start==(18.6,43.8) and t.GetWidth()==800000:
            path=[p,k.VECTOR2I(125000000,103800000),k.VECTOR2I(125050000,103850000),
                  k.VECTOR2I(136500000,103850000),k.VECTOR2I(t.GetEnd())]
            for j,(a,c) in enumerate(zip(path,path[1:])):
                seg=k.PCB_TRACK(b) if j else t
                seg.SetNet(t.GetNet());seg.SetLayer(t.GetLayer());seg.SetWidth(t.GetWidth())
                seg.SetStart(a);seg.SetEnd(c)
                if j:b.Add(seg)
fab_margin(board)
k.SaveBoard(str(Path('pcb/sg32.kicad_pcb').resolve()),board)
print('PCB',len(P),len(nets))







# Units are 50 mil, positive downward on the page.
def pos(x,y):return f'{x*1.27:.3f} {y*1.27:.3f}'
def at(x,y):return '(at '+pos(x,y)+' 0)'
def fx(sz=1,h=''):return f'(effects(font(size {sz} {sz})){h})'
def prop(key,v,x,y,hide=False):
    return f'(property "{key}" "{v}" {at(x,y)} {fx(1,"(hide yes)" if hide else "")})'
defs=[];items=[]
def note(t,x,y,size=2):
    items.append(f'(text "{t}" {at(x,y)} {fx(size,"(justify left)")} (uuid {uid(t)}))')
note('SG32    /    REV A     +     DEVELOPMENT ONLY',14,12,3)
note('01   XC7S15   /   FTGB196',14,24)
note('02   KEL 68 HAND FIT   /   PINOUT UNVERIFIED',141,24)
note('03   USB CONTROL',244,24)
note('04   CONFIG / CLOCK',363,24)
note('05   BIAS  /  POWER  /  TEST POINTS',141,116)
note('J1 hand fit after assembly. Pairing provisional. Do not connect to HR-TDC.',14,344,1.55)
note('J3 regulated 5 V only, center positive. J2 VBUS powers separate USB bridge. All passives shown by net.',14,350,1.55)
layout={'U1':(68,38,32),'J1':(185,38,10),'J2':(262,38,10),'U2':(322,38,12),'D1':(267,78,12),'U3':(383,38,12),'Y1':(399,65,12)}
note('06   USB JTAG + UART   /   TRANSLATION',466,24)
layout.update(U11=(494,98,12),U7=(495,38,12),U8=(572,38,12),U9=(572,70,12),U10=(493,70,12),Y2=(390,90,12))
for i in range(3):layout['U'+str(4+i)]=(174+i*98,131,12)
small=[r for r in P if r not in layout and not r.startswith('H')]
for i,r in enumerate(small):layout[r]=(151+(i%9)*55,150+12*(i//9),4)
for r,(v,f,x,y,ns,c,a,l) in P.items():
    libid='SG32:'+r
    X,Y,w=layout.get(r,(12+int(r[1:])*22 if r.startswith('H') else 0,260,4))
    nn=(len(ns)+1)//2;h=max(2,nn*2)
    pr=lambda x,y:prop('Reference',r,x,y-5)+prop('Value',v,x,y-3)+prop('Footprint',f,x,y,True)+prop('Datasheet','',x,y,True)
    sym=f'(symbol "{libid}" (pin_names (offset 1) {"hide" if not l else ""})(in_bom yes)(on_board yes){pr(0,0)}(symbol "{r}_0_1"(rectangle(start {pos(-w,1)})(end {pos(w,1-h)})(stroke(width 0.254)(type default))(fill(type background))))(symbol "{r}_1_1"'
    instance=f'(symbol(lib_id "{libid}") {at(X,Y)}(unit 1)(in_bom yes)(on_board yes)(uuid {uid(r)}){pr(X,Y)}'
    for i,(p,n) in enumerate(ns.items()):
        sign=-1 if i<nn else 1
        dx=sign*(w+4);dy=2*(i%nn);px=X+dx;py=Y+dy;end=px+sign*3
        sym+=f'(pin passive line (at {pos(dx,-dy)} {0 if sign<0 else 180})(length 5.08)(name "{l.get(p,"~")}" {fx(.88)})(number "{p}" {fx(.9)}))'
        idp=r+'.'+p
        instance+=f'(pin "{p}"(uuid {uid(idp)}))'
        if n=='-':items.append(f'(no_connect(at {pos(px,py)})(uuid {uid(idp+"nc")}))')
        else:
            items.append(f'(wire(pts(xy {pos(px,py)})(xy {pos(end,py)}))(stroke(width 0)(type default))(uuid {uid(idp+"w")}))')
            items.append(f'(label "{n}" (at {pos(end,py)} {180 if sign<0 else 0}) {fx(.9,"(justify left bottom)")}(uuid {uid(idp+"l")}))')
    defs.append(sym+'))')
    items.append(instance+f'(instances(project "sg32"(path "/{uid("root")}"(reference "{r}")(unit 1)))))')
Path('schematics/sg32.kicad_sch').write_text(f'(kicad_sch(version 20231120)(generator eeschema)(uuid {uid("root")})(paper "A1")(lib_symbols\n'+'\n'.join(defs)+')\n'+'\n'.join(items)+f'(sheet_instances(path "/"(page "1"))))')
export('assembly/CPL-A-DRAFT.csv','Designator Mid_X Mid_Y Layer Rotation',((r,x,round(72-y,4),'Top',a%360) for r,(v,f,x,y,ns,c,a,l) in P.items() if not r.startswith(('TP','H'))))

Path('schematics/SG32.kicad_sym').write_text('(kicad_symbol_lib\n (version 20231120)(generator kicad_symbol_editor)\n'+'\n'.join(defs).replace('(symbol "SG32:', '(symbol "')+')')
Path('schematics/sym-lib-table').write_text('(sym_lib_table\n (version 7)\n (lib (name "SG32")(type "KiCad")(uri "${KIPRJMOD}/SG32.kicad_sym")(options "")(descr "SG32 draft symbols")))')
for d in ['schematics','pcb']:
    p=Path(d+'/sg32.kicad_pro')
    if not p.exists():p.write_text('{"meta":{"filename":"sg32.kicad_pro","version":1}}')




# Nominal 1.6 mm JLC06161H-3313 dielectric/copper thicknesses, solver assumes Er=4.2.
board_path=Path('pcb/sg32.kicad_pcb')
text=board_path.read_text(encoding='utf8')
layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
die=[.0994,.55,.1088,.55,.0994]
stack=['(stackup','(layer "F.SilkS" (type "Top Silk Screen"))','(layer "F.Paste" (type "Top Solder Paste"))','(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))']
for j,la in enumerate(layers):
    stack.append(f'(layer "{la}" (type "copper") (thickness {0.035 if j in (0,5) else 0.0152}))')
    if j<5:
        kind='core' if j%2 else 'prepreg'
        stack.append(f'(layer "dielectric {j+1}" (type "{kind}") (thickness {die[j]}) (material "FR4") (epsilon_r 4.2))')
stack+=['(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))','(layer "B.Paste" (type "Bottom Solder Paste"))','(layer "B.SilkS" (type "Bottom Silk Screen"))','(dielectric_constraints yes))']
assert '(stackup' not in text
board_path.write_text(text.replace('(setup\n','(setup\n'+'\n'.join(stack)+'\n',1),encoding='utf8')
















