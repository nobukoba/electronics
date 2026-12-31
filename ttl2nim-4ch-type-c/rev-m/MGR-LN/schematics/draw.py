"""Regenerate the editable single-sheet MGR drawing from its approved wiring and parts tables."""
import csv,uuid,re,os,subprocess,tempfile
from pathlib import Path
from collections import defaultdict
from xml.etree import ElementTree as ET
os.chdir(Path(__file__).resolve().parent)
name='ttl2nim-mgr'
def table(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
catalog={r:v for v in table('../assembly/parts.csv') for r in v['Refs'].split(',')}
pins={(p['Reference'],p['Pin']):p['Net'] for p in table('connections.csv')}
pcb=Path('../pcb/'+name+'.kicad_pcb').read_text(encoding='utf8')
foot={r:f for f,r in re.findall(r'\(footprint "([^"]+)".*?\(property "Reference" "([^"]+)"',pcb,re.S)}
ink='24 53 78'
teal='0 103 105'
ground='75 89 100'
colors=dict(VCMP='168 66 8',VAMP='183 34 62',VREF='115 55 163',VNEG='24 81 178',VRAW='24 81 178',VSW='155 74 12',VUSB='155 74 12',VBUS='155 74 12',VBLOCK='155 74 12',VPUMP='155 74 12',GND=ground)
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'nobukoba/MGR/'+str(x)))
def mm(v):return round(1.27*v,4)
def xy(x,y):return f'{mm(x)} {mm(y)}'
def fx(h=1.4,c=ink,hide=False,just='',font=''):
    return f'(effects(font {font}(size {h} {h})(color {c} 1))'+(f'(justify {just})' if just else '')+(' hide' if hide else '')+')'
def prop(k,v,x,y,hide=False,h=1.52,c=ink):
    return f'(property "{k}" "{v}"(at {xy(x,y)} 0){fx(h,c,hide)})'
def pen(c=ink,t=.3):return f'(stroke(width {t})(type default)(color {c} 1))'
def path(points,c=ink,t=.3):
    return '(polyline(pts'+''.join(f'(xy {xy(x,-y)})' for x,y in points)+')'+pen(c,t)+'(fill(type none)))'
def box(w,h):
    return f'(rectangle(start {xy(-w,h)})(end {xy(w,-h)}){pen()}(fill(type none)))'
def st(text,x,y,h=1.3):return f'(text "{text}"(at {xy(x,-y)} 0){fx(h)})'
body=[];defs=[];symbols={};placed=set()
root=uid(name)
def add(s):body.append(s[:-1]+f'(uuid {uid(s)}))')
def note(t,x,y,h=1.4,c=ink):
    face='(face "Meiryo")' if not t.isascii() else ''
    add(f'(text "{t}"(exclude_from_sim no)(at {xy(x,y)} 0){fx(h,c,font=face)})')
def rule(x,y,a,b,c='165 190 204',width=.22):
    add(f'(polyline(pts(xy {xy(x,y)})(xy {xy(a,b)})){pen(c,width)}(fill(type none)))')
def define(k,shape,p,small=False):
    symbols[k]=p
    hidden='(pin_numbers hide)(pin_names hide)' if small else '(pin_names(offset .85))'
    ps=''
    for n,(x,y,angle,length,label,*kind) in p.items():
        ps+=f'(pin {kind[0] if kind else "passive"} line(at {xy(x,-y)} {angle})(length {mm(length)})(name "{label}"{fx(1.17)})(number "{n}"{fx(1.07)}))'
    defs.append(f'(symbol "MGR:{k}"{hidden}(in_bom yes)(on_board yes)'+prop('Reference',k[0],0,-5)+prop('Value',k,0,5)+prop('Footprint','',0,0,True)+prop('Datasheet','',0,0,True)+f'(symbol "{k}_0_1"{shape})(symbol "{k}_1_1"{ps}))')
define('R',box(2,.83),{1:(-4,0,0,2,'~'),2:(4,0,180,2,'~')},True)
define('RV',box(.83,2),{1:(0,-4,270,2,'~'),2:(0,4,90,2,'~')},True)
define('C',path([(-1.6,-.5),(1.6,-.5)])+path([(-1.6,.5),(1.6,.5)]),{1:(0,-3,270,2.5,'~'),2:(0,3,90,2.5,'~')},True)
define('D',path([(-1.5,-1.55),(-1.5,1.55),(1.5,0),(-1.5,-1.55)])+path([(1,-1.55),(1.5,-1.55),(1.5,1.55),(2,1.55)]),{2:(-4,0,0,2.5,'~'),1:(4,0,180,2.5,'~')},True)
define('TVS',box(2.1,1.5)+st('TVS',0,0,1.02),{1:(0,-3,270,1.5,'~'),2:(0,3,90,1.5,'~')},True)
for side,sign in [('in',1),('out',-1)]:
    define('J'+side,'(circle(center 0 0)(radius 2.54)'+pen()+'(fill(type none)))'+'(circle(center 0 0)(radius .62)'+pen()+'(fill(type none)))',{1:(sign*4,0,180 if sign==1 else 0,3.5,'~'),2:(0,4,90,2,'~')},True)
define('Jusb',box(7,20),{n:(10,y,180,3,l) for n,y,l in [('A9',-16,'VBUS'),('B9',-12,'VBUS'),('A5',0,'CC1'),('B5',10,'CC2'),('A12',14,'GND'),('B12',17,'GND'),('SH',19,'SH')]})
define('Usw',box(8,6),{1:(-11,-3,0,3,'VIN'),2:(-4,9,90,3,'GND'),3:(-11,3,0,3,'ON','input'),4:(4,9,90,3,'CT'),5:(11,3,180,3,'QOD'),6:(11,-3,180,3,'VOUT')})
define('Upump',box(9,7),{1:(12,3,180,3,'OUT'),2:(0,10,90,3,'GND'),3:(-12,-3,0,3,'VIN'),4:(-12,3,0,3,'EN','input'),5:(12,-5,180,3,'C1+'),6:(12,-1,180,3,'C1-')})
define('Ucmp',box(9,6)+st('TLV3601',0,0,1.35),{1:(12,0,180,3,'Q','output'),2:(0,9,90,3,'GND'),3:(-12,-2,0,3,'+','input'),4:(-12,2,0,3,'-','input'),5:(0,-9,270,3,'VCC')})
define('Uamp',box(10,6)+st('OPA695',0,0,1.4),{1:(13,0,180,3,'OUT','output'),2:(0,9,90,3,'V-'),3:(-13,2,0,3,'+','input'),4:(-13,-2,0,3,'-','input'),5:(-5,-9,270,3,'~{DIS}'),6:(2,-9,270,3,'V+')})
probe='164 52 108'
define('TP','(circle(center 0 0)(radius 1.02)'+pen(probe,.4)+'(fill(type none)))',{1:(0,2,90,1.2,'~')},True)
points=defaultdict(set);wires=[]
def put(r,k,x,y,dx=0,dy=-3,val=None):
    assert r not in placed
    placed.add(r);p=catalog[r]
    value=p['Value']
    if val is None:val=value.replace('R','').replace('u','uF').replace('n','nF') if r[0] in 'RC' else ''
    s=f'(symbol(lib_id "MGR:{k}")(at {xy(x,y)} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(r)})'
    if k=='TP':s=s.replace('(in_bom yes)','(in_bom no)')
    s+=prop('Reference',r,x+dx,y+dy-(1 if val else 0),c=probe if k=='TP' else ink)
    passive=r[0] in 'RC'
    s+=prop('Value',value,x+dx,y+dy+1.2,not passive,1.38,teal)
    if val and not passive:note(val,x+dx,y+dy+1.1,1.41,teal)
    for a,b in [('Footprint',foot[r]),('MPN',p['MPN']),('LCSC',p['LCSC']),('Datasheet',p['JLCPCB'])]:s+=prop(a,b,x,y,True)
    for n,(i,j,*_) in symbols[k].items():
        points[pins[r,str(n)]].add((x+i,y+j))
        s+=f'(pin "{n}"(uuid {uid((r,n))}))'
    body.append(s+f'(instances(project "{name}"(path "/{root}"(reference "{r}")(unit 1)))))')
def wire(net,*pts):
    points[net].update(pts)
    for a,b in zip(pts,pts[1:]):
        assert (a[0]==b[0]) != (a[1]==b[1]),(net,a,b)
        wires.append((net,a,b))
def label(n,x,y):
    points[n].add((x,y))
    add(f'(label "{n}"(at {xy(x,y)} 0){fx(1.41,colors.get(n,teal),just="left bottom")})')
def g(x,y):
    points['GND'].add((x,y))
    add(f'(global_label "GND"(shape bidirectional)(at {xy(x,y)} 0){fx(1.15,ground,just="left")})')
def shunt(r,n,x,y,base,off=6,common=False):
    k='RV' if r[0]=='R' else 'TVS' if r[0]=='D' else 'C'
    length=4 if k=='RV' else 3
    put(r,k,x,y,off,0)
    wire(n,(x,base),(x,y-length))
    if common:return y+length
    wire('GND',(x,y+length),(x,y+length+1))
    g(x,y+length+1)

define('Rrev',box(2,.83),{2:(-4,0,0,2,'~'),1:(4,0,180,2,'~')},True)
note('TTL2NIM   /   4 CH      +3.3 V LVCMOS   →   Fast NIM',52,13.1,2.19)
note('01    USB-C 電源・保護',32,17.6,1.56,teal)
note('02    起動制御',93,13.2,1.66,teal)
note('03    正電源・しきい値',156,12,1.7,teal)
note('04    負電源',265,12,1.7,teal)
put('J9','Jusb',19,40,-4,-22)
note('USB-C',16,40,1.4)
wire('VBUS',(29,28),(33,28),(33,24),(44,24));wire('VBUS',(29,24),(33,24));label('VBUS',34,24)
note('+5 V',37,21,1.35,colors['VBUS'])
shunt('D10','VBUS',38,30,24,5)
put('D1','D',48,24,1,-3.4,'PMEG2010ER')
for j,y in [(1,40),(2,50)]:
    n='CC'+str(j)
    wire(n,(29,y),(45,y));label(n,30,y)
    shunt('D'+str(10+j),n,36,y+4,y)
    put('R'+str(j),'R',49,y)
    wire('GND',(53,y),(54,y));g(54,y)
for y in [54,57,59]:wire('GND',(29,y),(31,y))
wire('GND',(31,54),(31,61));g(31,61)
put('U2','Usw',83,27,0,-8.9,'TPS22918')
wire('VBLOCK',(52,24),(72,24));label('VBLOCK',55,24)
wire('VBLOCK',(69,24),(69,30),(72,30))
put('C9','C',57,29,5,0);wire('VBLOCK',(57,24),(57,26))
wire('DAMP',(57,32),(57,36));label('DAMP',57,35)
put('R51','R',62,36,0,3.2,'15');wire('DAMP',(57,36),(58,36));wire('GND',(66,36),(68,36));g(68,36)
wire('GND',(79,36),(79,39));g(79,39)
shunt('C10','CT',87,42,36);label('CT',87,38)
wire('VSW',(94,30),(102,30),(102,17),(219,17),(219,30))
wire('VSW',(94,24),(102,24));label('VSW',105,17)
def pair(x,a,b,net,left,right):
    for y,r in [(24,a),(30,b)]:
        put(r,'R',x,y,0,-3 if y==24 else 3)
        wire('VSW',(left,y),(x-4,y))
        wire(net,(x+4,y),(right,y))
    wire(net,(right,24),(right,30))
pair(119,'R10','R50','VUSB',102,136)
pair(227,'R5','R9','VPUMP',219,237)
wire('VUSB',(136,24),(157,24),(157,53))
label('VUSB',145,24);shunt('C8','VUSB',144,32,24)
note('10 Ω ∥ 10 Ω ＝ 5 Ω',119,39,1.45)
note('10 Ω ∥ 10 Ω ＝ 5 Ω',224,39,1.45)
put('R6','Rrev',142,53);put('R7','R',172,53)
wire('VUSB',(146,53),(168,53))
wire('VCMP',(138,53),(104,53));shunt('C5','VCMP',116,60,53)
put('R3','Rrev',100,53);wire('VREF',(96,53),(76,53))
shunt('R4','VREF',83,60,53);shunt('C4','VREF',96,60,53)
wire('VAMP',(176,53),(196,53));shunt('C6','VAMP',196,60,53)
put('U1','Upump',264,27,0,-9.5,'LM2776')
wire('VPUMP',(237,24),(252,24));wire('VPUMP',(237,30),(252,30));label('VPUMP',239,24)
shunt('C1','VPUMP',242,38,30)
wire('GND',(264,37),(264,40));g(264,40)
put('C2','C',294,24,6,0)
wire('FLYP',(276,22),(285,22),(285,19),(294,19),(294,21));label('FLYP',277,22)
wire('FLYN',(276,26),(285,26),(285,28),(294,28),(294,27));label('FLYN',277,26)
wire('VRAW',(276,30),(310,30),(310,53),(280,53));label('VRAW',282,30)
shunt('C3','VRAW',294,38,30)
put('R8','Rrev',276,53);wire('VNEG',(272,53),(242,53));shunt('C7','VNEG',260,60,53)
note('R3・R4 で分圧',57,61,1.42)
note('VREF = VCMP / 3',57,65,1.45,colors['VREF'])
note('負電源 平滑フィルタ',294,61,1.42)
note('C3 → R8 → C7',294,65,1.45,colors['VNEG'])
note('VSW   +4.70 V',187,13,1.53,colors['VSW'])
note('VUSB   +4.26 V',176,30,1.56,colors['VUSB'])
note('比較器・増幅器へ分配',178,35,1.5,teal)
note('入力しきい値',86,72,1.48,teal)
note('比較器電源',139,72,1.48,teal)
note('増幅器 正電源',170,69,1.48,teal)
note('増幅器 負電源',253,72,1.48,teal)
rail=[('VREF',76,4,'+1.41 V'),('VCMP',128,-10,'+4.23 V'),('VAMP',181,-6,'+4.21 V'),('VNEG',242,13,'−3.60 V')]
for net,x,dy,v in rail:
    wire(net,(x,53),(x,181+dy));label(net,x,52+3)
    note(net+'   '+v,x+11,68,1.72,colors[net])
note('05    4チャンネル信号経路',35,70,1.85,teal)
note('50 Ω 終端時    約 −0.78 V',289,70,1.55,teal)
define('Ch',path([(-.5,-1.6),(-.5,1.6)])+path([(.5,-1.6),(.5,1.6)]),{1:(-3,0,0,2.5,'~'),2:(3,0,180,2.5,'~')},True)
for i in range(1,5):
    y=88+31*(i-1)
    def ref(k):return k[0]+str(i)+k[1:]
    ni,lp,q,s,d,o=[k+str(i) for k in ('IN','LP','Q','SUM','DRV','NIM')]
    note('CH '+str(i),16,y,1.98,teal)
    for j,x,k in [(i,26,'Jin'),(i+4,306,'Jout')]:
        h=y if j<=4 else y+4
        put('J'+str(j),k,x,h,0,-5,'LEMO 00')
        wire('GND',(x,h+4),(x,y+12))
    wire(ni,(30,y),(61,y));label(ni,31,y)
    shunt('D'+str(i+1),ni,39,y+6,y,common=True)
    wire('GND',(39,y+9),(39,y+12))
    shunt(ref('R1'),ni,52,y+6,y,common=True)
    wire('GND',(52,y+10),(52,y+12),(26,y+12));g(52,y+12)
    put(ref('R5'),'R',65,y)
    wire(lp,(69,y),(92,y));label(lp,82,y)
    put(ref('U1'),'Ucmp',104,y+2,-7,-8)
    wire('VREF',(76,y+4),(92,y+4))
    shunt(ref('C2'),'VREF',82,y+9,y+4)
    wire('VCMP',(104,y-7),(104,y-10),(128,y-10))
    shunt(ref('C1'),'VCMP',118,y-6,y-10)
    wire('GND',(104,y+11),(104,y+13));g(104,y+13)
    wire(q,(116,y+2),(142,y+2));label(q,134,y+2)
    put(ref('R2'),'R',146,y+2)
    wire(s,(150,y+2),(191,y+2));label(s,154,y+2)
    wire(s,(164,y+2),(164,y-11),(196,y-11))
    put(ref('R3'),'R',200,y-11,0,-3.3)
    wire(d,(204,y-11),(228,y-11),(228,y+4))
    put(ref('U2'),'Uamp',204,y+4,-13,-6.7)
    wire('GND',(191,y+6),(188,y+6),(188,y+10));g(188,y+10)
    wire('VAMP',(181,y-6),(217,y-6))
    for x in [199,206]:wire('VAMP',(x,y-6),(x,y-5))
    shunt(ref('C3'),'VAMP',217,y-2,y-6)
    wire('VNEG',(204,y+13),(242,y+13))
    put(ref('C4'),'Ch',252,y+13,0,-3.6)
    wire('VNEG',(242,y+13),(249,y+13));wire('GND',(255,y+13),(257,y+13));g(257,y+13)
    wire(d,(217,y+4),(262,y+4));label(d,249,y+4)
    put(ref('R4'),'R',266,y+4)
    wire(o,(270,y+4),(302,y+4));label(o,272,y+4)
    shunt('D'+str(i+5),o,286,y+9,y+4,common=True)
    wire('GND',(286,y+12),(306,y+12));g(306,y+12)
    for n,x,dy,v in rail:
        note(n,x+(-6 if n=='VNEG' else 5),y+dy-2 if n!='VAMP' else y+dy-2.8,1.43,colors[n])
    for j,(x,h) in enumerate([(57,-2.5),(80,-3.6),(138,-2.3),(257,-.3),(276,-.3)],1):
        note('P'+str(i)+str(j),x,y+h,1.48,probe)
# TP references are real single-pad footprints. Pxy are existing resistor pads only.
for i,x,y,h in [(1,102,12,17),(2,150,44,53),(4,128,44,53),(5,76,45,53),(6,188,44,53),(7,252,44,53),
                (3,194,28,34),(8,201,28,34),(9,208,28,34)]:
    r='TP'+str(i)
    n=pins[r,'1']
    catalog[r]=dict(Value=n,MPN='',LCSC='',JLCPCB='')
    put(r,'TP',x,y,4 if i==1 else 0,0 if i==1 else -2.7)
    wire(n,(x,y+2),(x,h))
wire('GND',(194,34),(208,34),(208,37))
g(208,37)
rule(12,199,318,199)
note('Rev MGR-LN   /   TTL2NIM-4CH-TYPE-C',42,205,1.85)
note('TP1〜9 は専用パッド。Pxy は既存抵抗の端子（x は CH 番号）。',132,205,1.45,probe)
note('電圧は GND 基準の計算例。USB 5.00 V、電源抵抗 0.20 Ω、D1 降下 0.25 V、全入力 High、出力各 50 Ω。',89,211,1.48)
note('● は接続点。交差のみは非接続。R は Ω、k は kΩ。J1〜J8 の外筒と J9 のシールドは共通 GND。',88,216,1.42)
note('D2〜D5・D11・D12   TPD1E05U06      /      D6〜D9   TPD1E01B04      /      D10   TPD1E10B06',88,221,1.31)

assert placed==set(catalog)
for n,a,b in wires:
    inside=sorted(p for p in points[n] if all(min(l,r)<=q<=max(l,r) for l,q,r in zip(a,p,b)))
    for p,q in zip(inside,inside[1:]):
        add(f'(wire(pts(xy {xy(*p)})(xy {xy(*q)})){pen(colors.get(n,teal),.39 if n in colors and n!="GND" else .26)})')
for n,pts in points.items():
    for p in sorted(pts):
        edges=sum((a!=p)+(b!=p) for net,a,b in wires if net==n and all(min(l,r)<=q<=max(l,r) for l,q,r in zip(a,p,b)))
        if edges>=3:add(f'(junction(at {xy(*p)})(diameter 1.05)(color {colors.get(n,teal)} 1))')
sch=name+'.kicad_sch'
Path(sch).write_text(f'(kicad_sch(version 20231120)(generator "ttl2nim")(uuid {root})(paper "A3")\n(title_block(title "TTL2NIM | 4-channel LVCMOS to Fast NIM")(rev "MGR-LN")(company "nobukoba / electronics"))\n(lib_symbols '+'\n'.join(defs)+')\n'+'\n'.join(body)+'\n(sheet_instances(path "/"(page "1"))))\n',encoding='utf8')
Path('MGR.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "ttl2nim")\n'+'\n'.join(defs).replace('"MGR:','"')+')\n',encoding='utf8')
Path('sym-lib-table').write_text('(sym_lib_table\n (version 7)\n (lib (name "MGR") (type "KiCad") (uri "${KIPRJMOD}/MGR.kicad_sym") (options "") (descr "MGR")))\n')
Path('fp-lib-table').write_text(Path('../pcb/fp-lib-table').read_text().replace('KIPRJMOD}/TTL2NIM.pretty','KIPRJMOD}/../pcb/TTL2NIM.pretty'))
cli=os.environ.get('KICAD_CLI','C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
def run(*args):subprocess.run([cli,'sch','export',*args,sch],check=True)
run('pdf','--draw-hop-over','-o','circuit.pdf')
with tempfile.TemporaryDirectory() as tmp:
    f=tmp+'/nets.xml'
    run('netlist','--format','kicadxml','-o',f)
    doc=ET.parse(f)
    actual={(a.get('ref'),a.get('pin')):net.get('name').lstrip('/') for net in doc.findall('.//nets/net') for a in net.findall('node')}
    for k in pins:
        if actual.get(k)!=pins[k]:print(k,pins[k],actual.get(k))
    assert actual==pins and len(pins)==228
    assert {c.get('ref'):c.findtext('footprint') for c in doc.findall('.//components/comp')}=={k:foot[k] for k in placed}
    print(len(placed),'components,',len(actual),'pins,',len(set(actual.values())),'nets OK')
subprocess.run([cli,'sch','erc','--exit-code-violations','-o','erc.rpt',sch],check=True)
subprocess.run(['pdftoppm','-scale-to','3300','-singlefile','-png','circuit.pdf','circuit'],check=True)
# Some KiCad builds embed the whole Meiryo collection. Keep the original glyph IDs.
from fontTools import subset
from fontTools.ttLib import TTFont
import io,struct,pypdf
doc=pypdf.PdfWriter(clone_from='circuit.pdf')
for obj in doc.pages[0]['/Resources']['/Font'].values():
    font=obj.get_object()
    if 'Meiryo' not in font.get('/BaseFont',''):continue
    cid=font['/DescendantFonts'][0].get_object()
    file=cid['/FontDescriptor']['/FontFile2']
    if not file.get_data().startswith(b'ttcf'):continue
    t=TTFont(io.BytesIO(file.get_data()),fontNumber=0)
    opts=subset.Options()
    opts.retain_gids=True
    sub=subset.Subsetter(options=opts)
    sub.populate(gids={g for g, in struct.iter_unpack('>H',cid['/CIDToGIDMap'].get_data())})
    sub.subset(t)
    buff=io.BytesIO()
    t.save(buff)
    file.set_data(buff.getvalue())
doc.write('compact.pdf')
subprocess.run(['pdftoppm','-scale-to','3300','-singlefile','-png','compact.pdf','compact'],check=True)
from PIL import Image,ImageChops
assert not ImageChops.difference(Image.open('circuit.png'),Image.open('compact.png')).getbbox()
os.replace('compact.pdf','circuit.pdf')
Path('compact.png').unlink()
import zipfile
with zipfile.ZipFile('MGR-LN-schematic.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in (sch,name+'.kicad_pro','sym-lib-table','MGR.kicad_sym','connections.csv','circuit.pdf'):z.write(f)
    z.writestr('fp-lib-table',Path('fp-lib-table').read_text().replace('../pcb/',''))
    for f in Path('../pcb/TTL2NIM.pretty').glob('*.kicad_mod'):z.write(f,'TTL2NIM.pretty/'+f.name)
