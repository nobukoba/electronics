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
define('R','R',rect(-2.54,1.016,2.54,-1.016),ends(2.54),True)
define('C','C',line(-.635,-1.9,-.635,1.9)+line(.635,-1.9,.635,1.9),ends(4.445),True)
define('NAND_ST','U',rect(-8.89,6.35,8.89,-6.35)+'(text "NAND / ST"(at 0 0 0) '+font(1)+')',
 [(-11.43,2.54,0,2.54,'A','input'),(-11.43,-2.54,0,2.54,'B','input'),(0,-8.89,90,2.54,'GND','power_in'),(11.43,0,180,2.54,'Y','output'),(0,8.89,270,2.54,'VCC','power_in')])
define('Cell','BT',rect(-6.35,5.08,6.35,-5.08),
 [(-8.89,2.54,0,2.54,'CLIP+','power_out'),(8.89,0,180,2.54,'CELL-','power_out'),(-8.89,-2.54,0,2.54,'CLIP+','passive')])
define('SMA','J',rect(-6.35,6.35,6.35,-6.35),
 [(8.89,y,180,2.54,'CASE','passive') for y in (3.81,1.27,-1.27,-3.81)]+[(-8.89,0,0,2.54,'RF','passive')])
define('LEMO','J',rect(-6.35,6.35,6.35,-6.35),
 [(-8.89,0,0,2.54,'RF','passive')]+[(8.89,y,180,2.54,'CASE','passive') for y in (3.81,1.27,-1.27,-3.81)])
def wire(x,y,u,v):
    body.append(f'(wire(pts(xy {xy(x,y)})(xy {xy(u,v)}))(stroke(width 0)(type default))(uuid {uid(str((x,y,u,v)))}))')
def label(n,x,y,left):
    orient='180' if left else '0'
    just='right' if left else 'left'
    body.append(f'(global_label "{n}"(shape bidirectional)(at {xy(x,y)} {orient})(effects(font(size 1.06 1.06))(justify {just}))(uuid {uid(n+str((x,y)))}))')
def place(r,x,y):
    k,ns,*_=parts[r]
    mpn,lcsc,maker,fp=catalog[k]
    key='LEMO' if r=='J2' else {'U':'NAND_ST','J':'SMA','B':'Cell'}.get(r[0],r[0])
    offset={'U':10.16,'J':8.89,'B':7.62}.get(r[0],3.175)
    xx=x-10.16 if r.startswith('U') else x
    fields=prop('Reference',r,xx,y-offset)+prop('Value',value(k),x,y+offset+(5.08 if r.startswith('U') else 0))
    for a,v in [('Footprint','PP417:'+fp),('Datasheet',source(k)),('MPN',mpn),('LCSC',lcsc),('Manufacturer',maker)]:
        fields+=prop(a,v,x,y,True)
    pl=''
    for i,((u,v,a,l,name,typ),net) in enumerate(zip(pins[key],ns),1):
        pl+=f'(pin "{i}"(uuid {uid(r+str(i))}))'
        px,py=x+u,y-v
        ex=px+(-3.81 if a==0 else 3.81 if a==180 else 0)
        ey=py+(-2.54 if a==270 else 2.54 if a==90 else 0)
        if (r,i) in linked: continue
        wire(px,py,ex,ey)
        label(net,ex,ey,a==0)
    body.append(f'''(symbol(lib_id "PP417:{key}")(at {xy(x,y)} 0)(unit 1)
    (in_bom yes)(on_board yes)(dnp {'yes' if SMA_BUILD and r=='J2' else 'no'})(uuid {uid(r)}) {fields} {pl}
    (instances(project "pulser-417"(path "/{page}"(reference "{r}")(unit 1)))))''')
text('417   /   NEGATIVE PULSE GENERATOR',17,21,2.4)
text('REV C     |     3 V COIN CELL     |     50 OHM LOAD     |     ENGINEERING PROTOTYPE',136,21,1.38)
linked={('U2',4),('U3',1),('U3',4),('R5',2),('R6',1)}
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
pair('C7','R5','MATCH',238.76,77.47,True)
pair('R4','C6','EN',55.88,119.38)
path((158.75,50.8),(187.96,50.8),(187.96,48.26),(227.33,48.26))
wire(187.96,48.26,187.96,43.18)
dot(187.96,48.26)
label('INV',187.96,43.18,False)
path((250.19,50.8),(267.97,50.8),(267.97,77.47),(257.81,77.47))
wire(267.97,50.8,271.78,50.8)
dot(267.97,50.8)
label('DRV',271.78,50.8,False)
for x,title,gate,rows in [
    (55.88,'01   Load-gated oscillator','U1',['R3']),
    (147.32,'02   Delayed inversion','U2',['C3','C4','C5']),
    (238.76,'03   Pulse and termination','U3',[])]:
    text(title,x-36,31,1.65)
    place(gate,x,50.8)
    for i,r in enumerate(rows):place(r,x,99.06+12.7*i)
place('BT1',55.88,149.86)
place('C8',147.32,149.86)
place('J1',217.17,123.19)
place('J2',261.62,123.19)
text('FIT J1 SMA ONLY. J2 = DNP. Pin 5 on bottom.' if SMA_BUILD else 'Install J1 OR J2 after PCBA. Never populate both.',202,138,1.16)
text('Supply bypass   /   C3, C4, C5 at U1, U2, U3',114,135.89)
text('Battery positive = SHIELD = coax shell',19,166,1.32)
text('VEE = battery negative. Do not ground VEE.',19,171,1.32)
text('EN goes high with a DC path from OUT to SHIELD.',19,178)
text('R1 / C1 set rate. R2 / C2 trim pulse width.',19,183)
text('C7 blocks DC. R3 applies a small sense current.',19,188)
text('Nominal targets at 3 V',205,144,1.45)
text('10 kHz    /    8 ns FWHM    /    -0.8 V into 50 ohm',205,150)
text('Timing and amplitude require bench calibration.',205,156)
lib='\n'.join(library.values())
write(SCH/'PP417.kicad_sym','(kicad_symbol_lib (version 20231120)(generator "pp417")'+lib+')')
write(SCH/'sym-lib-table','(sym_lib_table (version 7) (lib (name "PP417")(type "KiCad")(uri "${KIPRJMOD}/PP417.kicad_sym")(options "")(descr "Rev C")))')
lib='\n'.join(s.replace('(symbol "'+k+'"','(symbol "PP417:'+k+'"',1) for k,s in library.items())
sheet=f'''(kicad_sch (version 20231120)(generator "pp417")(uuid {page})(paper "A4")
(title_block(title "417 | selectable pocket pulser")(rev "C")(company "nobukoba / electronics"))
(lib_symbols {lib})'''+'\n'.join(body)+'(sheet_instances(path "/" (page "1"))))'
if SMA_BUILD:
    sheet=sheet.replace('selectable pocket pulser','SMA pocket pulser').replace('REV C     |','REV C SMA |')
write(SCH/'pulser-417.kicad_sch',sheet)
