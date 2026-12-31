# Included by y4.py in the generated Y4G schematic, with the shared symbol definitions.
unit=1.27
def mm(n):return round(n*unit,4)
def route(*pts):
    for (x,y),(a,b) in zip(pts,pts[1:]):
        assert (x==a) != (y==b),pts
        wire(mm(x),mm(y),mm(a),mm(b))
def tap(x,y):
    body.append(f'(junction (at {mm(x)} {mm(y)}) (diameter 0.84)(color 0 0 0 0)(uuid {uid("dot"+str((x,y)))}))')
def tag(n,x,y,left=False):label(n,mm(x),mm(y),left)
def note(t,x,y,h=1.36,color='47 73 95'):
    face='(face "Meiryo")' if not t.isascii() else ''
    body.append(f'(text "{t}" (exclude_from_sim no)(at {mm(x)} {mm(y)} 0)(effects(font {face}(size {h} {h})(color {color} 1))(justify left bottom))(uuid {uid(str((t,x,y)))}))')
def rule(x,y,u,v):
    body.append(f'(polyline (pts(xy {mm(x)} {mm(y)})(xy {mm(u)} {mm(v)}))(stroke(width .28)(type default)(color 121 157 173 1))(fill(type none))(uuid {uid("rule"+str((x,y,u,v)))}))')
def test(n,x,y):note('TP'+str(n),x,y,1.27,'176 82 18')
def section(t,x,y):note(t,x,y,1.86,'16 91 107')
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
    dx,dy,vx,vy=0,-2.65,0,2.65
    if orient in ('v','up'):
        key+='V'
        dx,dy,vx,vy=4,-1.2,4,1.2
    if r.startswith('U'):dx,dy,vx,vy=-6,-8,0,11.5
    if r=='U4':vx=-7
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

note('PP417  /  Y4G',12,15,2.35)
note('PMT 模擬パルサー',43,15,2.1)
note('50 Ω 終端目標    −800 mV   /   半値幅 3.4 ns   /   約 10 kHz',92,15,1.55)
note('試作検討用・製造保留',195,15,1.4,'176 82 18')
for y in (17,55,102):rule(12,y,222,y)
section('01   発振・パルス生成',12,21)
note('R1・C1 で周期、R2・C2 で遅延を設定',58,21)
note('CLK と INV の重なりを抽出',111,21)
for r,x,y in [('U1',35,38),('U2',82,38),('U3',123,40)]:
    put(r,x,y);supply(x,y)
put('R1',29,24,'rev')
route((25,24),(18,24),(18,36),(26,36));tap(18,36);tag('TIME',18,36,True);test(5,12,33)
route((33,24),(49,24),(49,38),(49,40),(49,53),(108,53),(108,42),(114,42))
route((44,38),(49,38));tap(49,38);tap(49,40)
put('C1',18,44,'v');route((18,36),(18,40));route((18,48),(18,51));tag(N,18,51)
route((26,40),(25,40));tag('EN',25,40,True)
tag('CLK',49,24);test(6,50,28)
put('R2',56,40)
route((49,40),(52,40));route((60,40),(64,40),(73,40))
put('C2',64,46,'v');route((64,40),(64,42));route((64,50),(64,51));tag(N,64,51)
tap(64,40);route((64,40),(64,31));tag('DELAY',64,31,True);test(7,57,28)
route((73,36),(72,36));tag(P,72,36,True)
route((91,38),(100,38),(114,38));tap(100,38)
route((100,38),(100,31));tag('INV',100,31);test(8,101,28)
route((132,40),(136,40));tag('LOGIC',136,40)
note('R15 へ',135,45)
rule(148,19,148,53)
section('測定基準',153,22)
note('GND   0 V',153,28,1.55);note('TP3・10   同軸外皮',176,28)
note('VEE   −2.5 V',153,34,1.55);note('TP2   電池負極・IC の GND 端子',176,34)
note('安定動作時の値。接地クリップは GND へ。',153,41)
note('VEE と同軸外皮を短絡しないこと。',153,46,1.42,'176 82 18')
note('裏面シルク    G = GND     11 = VIN     B = BASE',153,52)
section('02   駆動・負パルス生成',12,60)
section('03   波形整形・出力',86,60)
note('L2 は 27 Ω 抵抗。コイルは L1 のみ。',122,60)
note('× は未実装',203,60)
put('R15',25,87,'rev');put('R11',39,87,'rev')
route((21,87),(19,87));tag('LOGIC',19,87,True)
route((29,87),(32,87),(35,87));tap(32,87)
route((32,87),(32,80));tag('ZDRV',32,80,True)
route((43,87),(45,87),(49,87),(55,87))
put('C16',49,93,'v');route((49,87),(49,89));route((49,97),(49,99));tag(N,49,99)
branch('R12',49,87,72,P,True)
tap(45,87);route((45,87),(45,94));tag('BASE',45,94,True);test(12,34,94.5)
put('Q1',61,87)
route((61,93),(61,99));tag(N,61,99)
route((61,81),(61,76),(70,76))
branch('R7',61,76,63,P,True)
tag('PIN',61,76,True)
put('R9',74,76)
route((78,76),(82,76),(91,76));branch('C14',82,76,90,P)
route((82,76),(82,69));tag('DRV',82,69,True);test(9,76,66)
put('C10',95,76,'rev')
route((99,76),(104,76),(112,76));tap(104,76)
put('L1',116,76);put('R10',116,87)
route((104,76),(104,87),(112,87));tag('AC',104,87,True)
route((120,87),(128,87),(128,76));tap(128,76)
route((120,76),(128,76),(134,76),(140,76))
branch('R14',134,76,90,P)
route((128,76),(128,69));tag('MID',128,69)
put('L2',144,76,'rev')
route((148,76),(152,76),(162,76),(171,76),(176,76))
branch('R6',152,76,90,P);branch('C9',162,76,90,P)
tap(171,76);route((152,76),(152,69));tag('MATCH',152,69)
put('C7',180,76,'rev');put('R13',180,87,'rev')
route((171,76),(171,87),(176,87))
route((184,87),(189,87),(189,76));tap(189,76)
route((184,76),(189,76),(194,76),(201,76))
branch('R3',194,76,90,N)
route((194,76),(194,69));tag('OUT',194,69)
put('J1',208,76)
for y in [73,75,77,79]:
    route((215,y),(218,y))
    if y<79:route((218,y),(218,y+2))
    if y!=73:tap(218,y)
route((218,79),(218,84));tag(P,218,84)
note('TP12 は低容量プローブで測定',12,99)
note('L1 と R10 は並列',106,98)
note('C7 と R13 は並列',169,98)
note('J1 は一方のみ実装',200,98)
section('04   電源',12,107)
section('05   電圧監視・発振許可',93,107)
section('06   バイパス',158,107)
put('BT1',21,122)
route((14,120),(12,120),(12,124),(14,124))
route((12,120),(12,111),(34,111),(34,122),(37,122));tap(12,120)
tag('BAT_P',34,111);test(1,35,115)
route((28,122),(30,122),(30,136));tag(N,30,136)
put('SW1',43,122)
body.append(f'(no_connect (at {mm(49)} {mm(124)})(uuid {uid("off")}))')
route((37,126),(35,126),(35,133));tag(P,35,133)
route((49,120),(54,120),(63,120),(66,120))
put('U4',75,122)
route((63,120),(63,124),(66,124));tap(63,120)
branch('C13',54,120,135,N)
route((54,120),(54,112));tag('VIN',54,112);test(11,54,109)
route((84,120),(85,120));tag(P,85,120)
route((75,129),(75,137),(86,137),(86,124),(84,124))
tap(75,137);route((75,137),(72,137));tag(N,72,137,True)
put('U5',111,122)
route((101,120),(99,120));tag('VIN',99,120,True)
route((101,124),(99,124));tag(N,99,124,True)
route((121,122),(133,122),(145,122));tag('EN',145,122);test(4,145,119)
put('R4',133,116,'v');route((133,122),(133,120));route((133,112),(133,110));tag('OUT',133,110)
put('C6',133,128,'v');route((133,122),(133,124));route((133,132),(133,133));tag(N,133,133);tap(133,122)
note('SW1 オン時、VIN − VEE は電池の負荷時電圧。U4 の出力を 0 V とする。',12,145)
note('VIN − VEE が公称 2.93 V を下回ると U5 が EN を下げ、U1 を停止する。',12,151)
for i,r in enumerate(['C8','C3','C4','C5','C15']):
    x=164+i*12
    put(r,x,121,'v')
    route((x,113),(x,117));route((x,125),(x,129))
    for y in (113,129):
        if i:route((x-12,y),(x,y))
        if i<4:tap(x,y)
for n,y in [(P,113),(N,129)]:
    route((164,y),(161,y));tag(n,161,y,True)
assert placed==set(parts),set(parts)-placed
