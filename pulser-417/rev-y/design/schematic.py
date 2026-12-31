"""Build the A4 circuit sheet and the project-local KiCad symbol library."""
from parts import *
page=uid('sheet')
body=[]
library={}
pins={}
def font(h=1.15,hidden=False):
    return f'(effects (font (size {h} {h})) {"hide" if hidden else ""})'
def prop(key,val,x,y,hide=False):
    return f'(property "{key}" "{val}" (at {xy(x,y)} 0) {font(1.12,hide)})'
def text(t,x,y,h=1.18):
    body.append(f'(text "{t}" (exclude_from_sim no) (at {xy(x,y)} 0) (effects (font (size {h} {h})) (justify left bottom)) (uuid {uid(t+str(x)+str(y))}))')
def line(x,y,a,b):
    return f'(polyline (pts(xy {x} {y})(xy {a} {b}))(stroke(width .254)(type default))(fill(type none)))'
def rect(x,y,u,v):
    return f'(rectangle(start {x} {y})(end {u} {v})(stroke(width .254)(type default))(fill(type background)))'
def define(key,prefix,shape,term,hide=False):
    pins[key]=term
    args='(pin_numbers hide)(pin_names hide)' if hide else '(pin_names (offset .75))'
    s=f'''(symbol "{key}" {args} (in_bom yes)(on_board yes)
    {prop("Reference",prefix,0,5.08)} {prop("Value",key,0,-5.08)}
    {prop("Footprint","",0,0,True)}{prop("Datasheet","",0,0,True)}
    (symbol "{key}_0_1" {shape}) (symbol "{key}_1_1" '''
    for i,(x,y,a,l,name,typ) in enumerate(term,1):
        s+=f'(pin {typ} line (at {x} {y} {a})(length {l})(name "{name}" {font(1.02)})(number "{i}" {font(1)}))'
    library[key]=s+'))'
def ends(l):
    return [(-5.08,0,0,l,'~','passive'),(5.08,0,180,l,'~','passive')]
coil=''.join(f'(arc (start {x} 0)(mid {x+.635} .635)(end {x+1.27} 0)(stroke(width .254)(type default))(fill(type none)))' for x in [-2.54,-1.27,0,1.27])
define('L','L',coil,ends(2.54),True)
define('R','R',rect(-2.54,1.016,2.54,-1.016),ends(2.54),True)
define('C','C',line(-.635,-1.9,-.635,1.9)+line(.635,-1.9,.635,1.9),ends(4.445),True)
define('NAND_ST','U',rect(-8.89,6.35,8.89,-6.35)+'(text "NAND / ST"(at 0 0 0) '+font(1)+')',
 [(-11.43,2.54,0,2.54,'A','input'),(-11.43,-2.54,0,2.54,'B','input'),(0,-8.89,90,2.54,'GND','power_in'),(11.43,0,180,2.54,'Y','output'),(0,8.89,270,2.54,'VCC','power_in')])
define('AND2','U',rect(-8.89,6.35,8.89,-6.35)+'(text "AND / LVC"(at 0 0 0) '+font(1)+')',
 pins['NAND_ST'][:3]+[(11.43,0,180,2.54,'Y','output')]+pins['NAND_ST'][4:])
define('Q','Q',rect(-5.08,5.08,5.08,-5.08),[(-7.62,0,0,2.54,'B','passive'),(0,-7.62,90,2.54,'E','passive'),(0,7.62,270,2.54,'C','passive')])
define('S','SW',line(-3.81,0,3.4,2.54),
 [(7.62,2.54,180,3.81,'ON','power_out'),(-7.62,0,0,3.81,'COM','passive'),(7.62,-2.54,180,3.81,'OFF','passive'),(-7.62,-5.08,0,3.81,'CASE','passive')])
define('Cell','BT',rect(-6.35,5.08,6.35,-5.08),
 [(-8.89,2.54,0,2.54,'CLIP+','power_out'),(8.89,0,180,2.54,'CELL-','power_out'),(-8.89,-2.54,0,2.54,'CLIP+','passive')])
define('LDO','U',rect(-8.89,6.35,8.89,-6.35),
 [(-11.43,2.54,0,2.54,'IN','power_in'),(0,-8.89,90,2.54,'GND','power_in'),(-11.43,-2.54,0,2.54,'EN','input'),(11.43,-2.54,180,2.54,'NC','passive'),(11.43,2.54,180,2.54,'OUT','power_out')])
define('COAX','J',rect(-6.35,6.35,6.35,-6.35),
 [(8.89,y,180,2.54,'CASE','passive') for y in (3.81,1.27,-1.27,-3.81)]+[(-8.89,0,0,2.54,'RF','passive')])
def wire(x,y,u,v):
    body.append(f'(wire(pts(xy {xy(x,y)})(xy {xy(u,v)}))(stroke(width 0)(type default))(uuid {uid(str((x,y,u,v)))}))')
def label(n,x,y,left):
    orient='180' if left else '0'
    just='right' if left else 'left'
    body.append(f'(global_label "{n}"(shape bidirectional)(at {xy(x,y)} {orient})(effects(font(size 1.06 1.06))(justify {just}))(uuid {uid(n+str((x,y)))}))')
def place(r,x,y):
    k,ns,*_=parts[r]
    mpn,lcsc,maker,fp=catalog[k]
    key='LDO' if k=='ldo' else 'AND2' if k=='and2' else {'U':'NAND_ST','J':'COAX','B':'Cell'}.get(r[0],r[0])
    if r=='L2' and not dual:key='R'
    offset={'S':7.62,'U':10.16,'J':8.89,'B':7.62}.get(r[0],3.175)
    if r=='Q1':offset=10.16
    xx=x-10.16 if r.startswith('U') else x
    if r=='Q1':xx=x-10.16
    fields=prop('Reference',r,xx,y-offset)+prop('Value',value(k),xx if r=='Q1' else x,y+offset+(5.08 if r.startswith('U') else 0))
    for a,v in [('Footprint','PP417:'+fp),('Datasheet',source(k)),('MPN',mpn),('LCSC',lcsc),('Manufacturer',maker)]:
        fields+=prop(a,v,x,y,True)
    pl=''
    for i,((u,v,a,l,name,typ),net) in enumerate(zip(pins[key],ns),1):
        pl+=f'(pin "{i}"(uuid {uid(r+str(i))}))'
        px,py=x+u,y-v
        ex=px+(-3.81 if a==0 else 3.81 if a==180 else 0)
        ey=py+(-2.54 if a==270 else 2.54 if a==90 else 0)
        if r=='SW1' and i==3:
            body.append(f'(no_connect (at {xy(px,py)})(uuid {uid("off")}))')
            continue
        if (r,i) in linked: continue
        wire(px,py,ex,ey)
        label(net,ex,ey,a==0)
    body.append(f'''(symbol(lib_id "PP417:{key}")(at {xy(x,y)} 0)(unit 1)
    (in_bom yes)(on_board yes)(dnp {"yes" if r in dnp else "no"})(uuid {uid(r)}) {fields} {pl}
    (instances(project "pulser-417"(path "/{page}"(reference "{r}")(unit 1)))))''')
text('417   /   PM4 PULSE SHAPER',17,21,2.4)
text('REV Y     |     3 V COIN CELL     |     50 OHM LOAD     |     ENGINEERING PROTOTYPE',136,21,1.38)
linked={('U2',4),('U3',1),('R6',1)}
def path(*points):
    for a,b in zip(points,points[1:]):wire(*a,*b)
def dot(x,y):
    body.append(f'(junction (at {xy(x,y)}) (diameter 0)(color 0 0 0 0)(uuid {uid("j"+str(x)+str(y))}))')
def pair(a,b,net,x,y,shunt=False):
    linked.update([(a,2),(b,1)])
    place(a,x-13.97,y)
    place(b,x+13.97,y)
    path((x-8.89,y),(x,y),(x+8.89,y))
    dot(x,y)
    if shunt:
        path((x,y),(x,96.52),(x+8.89,96.52))
        place('R6',x+13.97,96.52)
        dot(x,96.52)
        wire(x,96.52,x-5.08,96.52)
        label(net,x-5.08,96.52,True)
    else:
        wire(x,y,x,y+7.62)
        label(net,x,y+7.62,False)
pair('R1','C1','TIME',55.88,77.47)
pair('R2','C2','DELAY',147.32,77.47)
pair('C7','L2','MATCH',238.76,77.47,True)
pair('R4','C6','EN',55.88,119.38)
path((158.75,50.8),(187.96,50.8),(187.96,48.26),(227.33,48.26))
wire(187.96,48.26,187.96,43.18)
dot(187.96,48.26)
label('INV',187.96,43.18,False)
place('R12',266.70,64.77)
place('R11',193.04,64.77)
place('Q1',198.12,83.82)
place('C15',106.68,132.08)
place('R7',193.04,99.06)
place('R9',193.04,111.76)
place('C10',193.04,124.46)
place('C14',224.79,147.32)
place('R10',260.35,147.32)
place('L1',187.96,139.7)
place('C12',187.96,152.4)
for x,title,gate,rows in [
    (55.88,'01   Load-gated oscillator','U1',['R3']),
    (147.32,'02   Delayed inversion','U2',['C3','C4','C5']),
    (238.76,'03   Pulse and termination','U3',[])]:
    text(title,x-36,31,1.65)
    place(gate,x,50.8)
    for i,r in enumerate(rows):place(r,x,99.06+12.7*i)
place('U4',104.14,95.25)
place('C13',106.68,120.65)
place('SW1',100.33,149.86)
place('BT1',55.88,149.86)
place('C8',147.32,149.86)
place('C9',252.73,106.68)
place('J1',238.76,123.19)
text('J1   /   BWSMA-KE-P001 ONLY' if SMA_ONLY else 'J1   /   BWSMA-KE-P001 or EPL.00.250.NTN',202,138,1.16)
text('Supply bypass   /   C3, C4, C5, C15',130,135.89)
text('SW1 ON feeds VIN. SHIELD = regulated +2.5 V.',19,166,1.32)
text('VEE = battery negative. Do not ground VEE.',19,171,1.32)
text('EN goes high with a DC path from OUT to SHIELD.',19,178)
text('R1 / C1 set rate. R2/C2 set Q1 drive time.',19,183)
text('C7 blocks DC. R3 applies a small sense current.',19,188)
text('2.5 V   /   ~10 kHz   /   3.5 ns   /   -0.8 V into 50 ohm',208,157,1.22)

text('Dual: fit L2, C14 and R10.' if dual else 'L2 = 10 ohm. Omit C14 and R10.',208,162)
text('Bottom test pads    /    reference = SHIELD only',116,166)
text('1 BAT_P    2 VEE    G SHIELD (3, 10)',116,171)
text('4 EN    5 TIME    6 CLK    7 DELAY    8 INV    9 DRV',116,176)
text('Probe J1 with one 50 ohm termination.',116,181)
lib='\n'.join(library.values())
write(SCH/'PP417.kicad_sym','(kicad_symbol_lib (version 20231120)(generator "pp417")'+lib+')')
write(SCH/'sym-lib-table','(sym_lib_table (version 7) (lib (name "PP417")(type "KiCad")(uri "${KIPRJMOD}/PP417.kicad_sym")(options "")(descr "Rev Y")))')
lib='\n'.join(s.replace('(symbol "'+k+'"','(symbol "PP417:'+k+'"',1) for k,s in library.items())
sheet=f'''(kicad_sch (version 20231120)(generator "pp417")(uuid {page})(paper "A4")
(title_block(title "417 | selectable pocket pulser")(rev "Y")(company "nobukoba / electronics"))
(lib_symbols {lib})'''+'\n'.join(body)+'(sheet_instances(path "/" (page "1"))))'
write(SCH/'pulser-417.kicad_sch',sheet)
