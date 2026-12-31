# Included by y4.py in the generated Y4G schematic, with the shared symbol definitions.
unit=1.27
def mm(n):return round(n*unit,4)
def route(*pts):
    for (x,y),(a,b) in zip(pts,pts[1:]):
        assert (x==a) != (y==b),pts
        wire(mm(x),mm(y),mm(a),mm(b))
def tap(x,y):
    body.append(f'(junction (at {mm(x)} {mm(y)}) (diameter 1.05)(color 0 0 0 0)(uuid {uid("dot"+str((x,y)))}))')
def tag(n,x,y,left=False):label(n,mm(x),mm(y),left)
def note(t,x,y,h=1.72,color='47 73 95'):
    face='(face "Meiryo")' if not t.isascii() else ''
    body.append(f'(text "{t}" (exclude_from_sim no)(at {mm(x)} {mm(y)} 0)(effects(font {face}(size {h} {h})(color {color} 1))(justify left bottom))(uuid {uid(str((t,x,y)))}))')
def rule(x,y,u,v):
    body.append(f'(polyline (pts(xy {mm(x)} {mm(y)})(xy {mm(u)} {mm(v)}))(stroke(width .28)(type default)(color 121 157 173 1))(fill(type none))(uuid {uid("rule"+str((x,y,u,v)))}))')
def test(n,x,y):note('TP'+str(n),x,y,1.6,'176 82 18')
def section(t,x,y):note(t,x,y,2.65,'16 91 107')
# Distinct vertical symbols keep fields horizontal. Preserve pad numbering.
for key,shape,l in [('R',rect(-1.016,2.54,1.016,-2.54),2.54),('C',line(-1.9,.635,1.9,.635)+line(-1.9,-.635,1.9,-.635),4.445)]:
    define(key+'V',key,shape,[(0,5.08,270,l,'~','passive'),(0,-5.08,90,l,'~','passive')],True)
# Conventional NPN symbol, base left and collector above.
define('Q','Q',line(-2.54,3.4,-2.54,-3.4)+line(-2.54,1.27,0,3.81)+line(-2.54,-1.27,0,-3.81)+line(0,-3.81,-1.55,-3.32)+line(0,-3.81,-.49,-2.26),
       [(-7.62,0,0,5.08,'~','passive'),(0,-7.62,90,3.81,'~','passive'),(0,7.62,270,3.81,'~','passive')])
placed=set()
def put(r,x,y,orient=''):
    assert r not in placed
    placed.add(r)
    k,ns,*_=parts[r]
    mpn,lcsc,maker,fp=catalog[k]
    key={'SW1':'S','BT1':'Cell','J1':'COAX','U4':'LDO','U5':'UV','U3':'AND2','U1':'NAND_ST','U2':'NAND_ST','L2':'R'}.get(r,r[0])
    dx,dy,vx,vy=0,-3.3,0,3.3
    if orient in ('v','up'):
        key+='V'
        dx,dy,vx,vy=5,-1.45,5,1.45
    if r.startswith('U'):dx,dy,vx,vy=-6,-8,0,12
    if r=='U4':vx=-8
    if r=='Q1':dx,dy,vx,vy=5,-1.5,7,1.5
    if r in ['J1','BT1','SW1']:dy,vy=-8,9
    val={'L2':'27R','U5':'TLV803S','J1':'SMA / LEMO 00'}.get(r,value(k))
    fields=prop('Reference',r,mm(x+dx),mm(y+dy))+prop('Value',val,mm(x+vx),mm(y+vy))
    for name,v in [('Footprint','PP417:'+fp),('Datasheet',source(k)),('MPN',mpn),('LCSC',lcsc),('Manufacturer',maker)]:
        fields+=prop(name,v,mm(x),mm(y),True)
    pl=''.join(f'(pin "{i}"(uuid {uid(r+str(i))}))' for i in range(1,len(ns)+1))
    angle=180 if orient in ('rev','up') else 0
    body.append(f'(symbol(lib_id "PP417:{key}")(at {mm(x)} {mm(y)} {angle})(unit 1)(in_bom yes)(on_board yes)(dnp {"yes" if r in dnp else "no"})(uuid {uid(r)}) {fields} {pl}(instances(project "pulser-417"(path "/{page}"(reference "{r}")(unit 1)))))')
def supply(x,y):
    route((x,y-7),(x,y-10));tag(P,x,y-10)
    route((x,y+7),(x,y+9));tag(N,x,y+9)
def branch(r,x,y,end,n,up=False):
    d=-1 if up else 1
    assert n in parts[r][1]
    put(r,x,y+d*8,'v' if parts[r][1][0 if up else 1]==n else 'up')
    route((x,y),(x,y+d*4));route((x,y+d*12),(x,end));tag(n,x,end)
    tap(x,y)
note('PP417   /   Y4G',15,18,3.4)
note('PMT 模擬パルサー',59,18,2.8)
note('50 Ω 終端時の目標    −800 mV   /   半値幅 3.4 ns   /   約 10 kHz',143,18,2.1)
note('試作検討用   •   製造保留',272,18,1.75,'176 82 18')
for y in (22,83,147):rule(14,y,316,y)
section('01   発振とパルス幅の設定',15,29)
note('R1 と C1 で周期を設定',19,36)
note('R2 と C2 で遅延を調整',78,36)
note('CLK と INV の重なりを抽出',136,36)
for r,x,y in [('U1',42,56),('U2',109,56),('U3',166,58)]:
    put(r,x,y);supply(x,y)
# U1 feedback loop
put('R1',42,40,'rev')
route((38,40),(23,40),(23,54),(33,54));tap(23,54);tag('TIME',23,54,True);test(5,16,51)
route((46,40),(62,40),(62,56),(62,58),(62,77),(149,77),(149,60),(157,60))
route((51,56),(62,56));tap(62,56);tap(62,58)
put('C1',23,64,'v');route((23,54),(23,60));route((23,68),(23,72));tag(N,23,72)
route((33,58),(30,58));tag('EN',30,58,True)
tag('CLK',62,40);test(6,63,45)
put('R2',76,58)
route((62,58),(72,58));route((80,58),(88,58),(100,58))
branch('C2',88,58,73,N)
route((88,58),(88,48));tag('DELAY',88,48,True);test(7,81,45)
route((100,54),(97,54));tag(P,97,54,True)
route((118,56),(131,56),(157,56));tap(131,56)
route((131,56),(131,49));tag('INV',131,49);test(8,132,46)
route((175,58),(184,58));tag('LOGIC',184,58)
note('中段の R15 へ',180,65)
rule(203,26,203,79)
section('測定の基準',211,30)
note('GND   /   0 V',211,39,1.9)
note('TP3・TP10    同軸外皮と共通',246,39,1.65)
note('VEE   /   −2.5 V',211,47,1.85)
note('TP2    電池負極・各 IC の GND 端子',246,47,1.65)
note('電圧は LDO 安定時の値。接地クリップは GND に接続。',211,56,1.62)
note('VEE と同軸外皮を短絡しないこと。',211,63,1.62,'176 82 18')
note('裏面の測定点    G = TP3・10    11 = VIN    B = TP12',211,73,1.55)

section('02   ベース駆動と負パルス生成',15,90)
section('03   波形整形と出力整合',120,90)
note('L2 は抵抗 27 Ω。コイルは L1 のみ。',190,90)
note('× 印の C9・C14 は未実装',266,90)
put('R15',32,125,'rev');put('R11',55,125,'rev')
route((28,125),(23,125));tag('LOGIC',23,125,True)
route((36,125),(43,125),(51,125));tap(43,125)
route((43,125),(43,117));tag('ZDRV',43,117,True)
route((59,125),(64,125),(68,125),(77,125))
branch('C16',68,125,142,N)
branch('R12',68,125,107,P,True)
tap(64,125);route((64,125),(64,134));tag('BASE',64,134,True);test(12,56,131.5)
put('Q1',83,125)
route((83,131),(83,142));tag(N,83,142)
route((83,119),(83,111),(97,111));tap(83,111)
branch('R7',83,111,96,P,True)
tag('PIN',83,111,True)
put('R9',101,111)
route((105,111),(114,111),(126,111));branch('C14',114,111,128,P)
route((114,111),(114,103));tag('DRV',114,103,True);test(9,108,100)
put('C10',130,111,'rev')
route((134,111),(144,111),(157,111));tap(144,111)
put('L1',161,111);put('R10',161,125)
route((144,111),(144,125),(157,125));tag('AC',144,125,True)
route((165,125),(178,125),(178,111));tap(178,111)
route((165,111),(178,111),(188,111),(201,111))
branch('R14',188,111,128,P)
route((178,111),(178,102));tag('MID',178,102)
put('L2',205,111,'rev')
route((209,111),(218,111),(232,111),(242,111),(248,111))
branch('R6',218,111,128,P);branch('C9',232,111,128,P)
tap(242,111);route((218,111),(218,102));tag('MATCH',218,102)
put('C7',252,111,'rev');put('R13',252,126,'rev')
route((242,111),(242,126),(248,126))
route((256,126),(262,126),(262,111));tap(262,111)
route((256,111),(262,111),(272,111),(285,111))
branch('R3',272,111,128,N)
route((272,111),(272,102));tag('OUT',272,102)
put('J1',292,111)
for y in [108,110,112,114]:
    route((299,y),(304,y))
    if y<114:route((304,y),(304,y+2))
    if y!=108:tap(304,y)
route((304,114),(304,120));tag(P,304,120)
note('Q1 の測定は低容量プローブを使用',16,141)
note('L1 と R10 は並列',145,139)
note('C7 と R13 は並列',236,139)
note('J1 はどちらか一方を実装',277,139)
section('04   電池・安定化電源',15,154)
section('05   電圧監視と発振許可',134,154)
section('06   バイパス',240,154)
put('BT1',31,177)
route((24,175),(20,175),(20,179),(24,179))
route((20,175),(20,163),(47,163),(47,177),(52,177));tap(20,175)
tag('BAT_P',47,163);test(1,48,168)
route((38,177),(41,177),(41,191));tag(N,41,191)
put('SW1',58,177)
body.append(f'(no_connect (at {mm(64)} {mm(179)})(uuid {uid("off")}))')
route((52,181),(49,181),(49,191));tag(P,49,191)
route((64,175),(76,175),(89,175),(95,175))
put('U4',104,177)
route((89,175),(89,179),(95,179));tap(89,175)
branch('C13',76,175,191,N)
route((76,175),(76,165));tag('VIN',76,165);test(11,76,161)
route((113,175),(119,175));tag(P,119,175)
route((104,184),(104,193),(119,193),(119,179),(113,179))
tap(104,193);route((104,193),(100,193));tag(N,100,193,True)
note('SW1 オン時、VIN − VEE が電池の負荷時電圧。',16,202)
note('U4 の出力が同軸外皮の 0 V。VEE はその 2.5 V 下。',16,209)
put('U5',154,177)
route((144,175),(141,175));tag('VIN',141,175,True)
route((144,179),(141,179));tag(N,141,179,True)
route((164,177),(184,177),(206,177));tag('EN',206,177);test(4,206,174)
branch('R4',184,177,161,'OUT',True)
branch('C6',184,177,193,N)
note('VIN − VEE が公称 2.93 V を下回ると U5 が EN を下げる。',134,202)
note('EN は U1 の入力へ。電池を切り離すには SW1 をオフ。',134,209)
for i,r in enumerate(['C8','C3','C4','C5','C15']):
    x=248+i*14
    put(r,x,174,'v')
    route((x,165),(x,170));route((x,178),(x,183))
    for y in (165,183):
        if i:route((x-14,y),(x,y))
        if i<4:tap(x,y)
for n,y in [(P,165),(N,183)]:
    route((248,y),(243,y));tag(n,243,y,True)
assert placed==set(parts),set(parts)-placed
