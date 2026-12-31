"""Generate PCB and the matching custom footprint library for Rev Y."""
from parts import *

def track(net,*points,w=.25,side='B'):
    points=[(x-1.4 if x>=22.35 else x,y) for x,y in points]
    for (x,y),(u,v) in zip(points,points[1:]):
        b.append(f'(segment (start {xy(x+100,y+80)}) (end {xy(u+100,v+80)}) (width {w}) (layer "{side}.Cu") (net {number(net)}))')
def via(net,x,y):
    if x>=22.35:x-=1.4
    if net==P: assert math.hypot(x-17.9,y-12.4)>10.6
    b.append(f'(via (at {xy(x+100,y+80)}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {number(net)}))')
def fptext(r,lib=False):
    k,ns,x,y,ang=parts[r]
    fp=catalog[k][3]
    side='F' if k in ('clip','sma') or lib else 'B'
    mir=' (justify mirror)' if side=='B' else ''
    a=0 if lib else ang
    loc='' if lib else f'(at {xy(x+99.4,y+80)} {a}) (tstamp {uid(r+"fp")}) (path "/{uid(r)}")'
    name=fp if lib else 'PP417:'+fp
    s=[f'(footprint "{name}" (layer "{side}.Cu") {loc} (attr smd)']
    if not lib and r in dnp:s[0]=s[0].replace('(attr smd)','(attr smd dnp)')
    if k=='sma':
        if not SMA_ONLY:s[0]=s[0].replace('(attr smd)','(attr through_hole)')
        s.append('(model "${KIPRJMOD}/J1.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 180)))')
    else:
        model={
               'SOT23_RF':'Package_TO_SOT_SMD.3dshapes/SOT-23.step',
               'L0603':'Inductor_SMD.3dshapes/L_0603_1608Metric.step',
               'R0603_RF':'Resistor_SMD.3dshapes/R_0603_1608Metric.step',
               'R0603':'Resistor_SMD.3dshapes/R_0603_1608Metric.step',
               'C0603':'Capacitor_SMD.3dshapes/C_0603_1608Metric.step',
               'C0805':'Capacitor_SMD.3dshapes/C_0805_2012Metric.step',
               'SC70_5':'Package_TO_SOT_SMD.3dshapes/SOT-353_SC-70-5.step','SOT23_5':'Package_TO_SOT_SMD.3dshapes/SOT-23-5.step'}.get(fp)
        if model:
            if k not in ('sma','clip'):model='${KICAD10_3DMODEL_DIR}/'+model
            rot=180 if k in ('gate','and2','ldo','npn') else 0
            s.append(f'(model "{model}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {rot})))')
    if not lib:
        mpn,code,brand,_=catalog[k]
        for key,val in [('MPN',mpn),('LCSC',code),('Manufacturer',brand),('Datasheet',source(k))]:
            s.append(f'(property "{key}" "{val}")')
    for field,v,dy in [('reference','REF**' if lib else r,-1),('value',fp if lib else value(k),1)]:
        s.append(f'(fp_text {field} "{v}" (at 0 {dy} {a}) (layer "{side}.Fab") hide (effects (font (size .7 .7) (thickness .11)){mir}))')
    for i,(u,v,w,h,layer,paste) in enumerate(padlist(fp),1):
        if lib and k not in ('clip','sma'):
            v=-v
            layer='B' if layer=='F' else 'F'
        if k=='MSK12C02':i=min(i,4)
        stencil=f'"{layer}.Paste"' if paste and r not in dnp else ''
        net='' if lib else f'(net {number(ns[i-1])} "{ns[i-1]}")'
        if k=='sma':
            s.append(f'(pad "{i}" thru_hole circle (at {xy(u,v)} {a}) (size {w} {h})(drill 0.85)(zone_connect 1)(layers "*.Cu" "*.Mask") {net})')
            continue
        s.append(f'(pad "{i}" smd rect (at {xy(u,v)} {a}) (size {w} {h}) (layers "{layer}.Cu" "{layer}.Mask" {stencil}) {net})')
    if k=='sma':
        # Local +X points towards the board edge, mounted at 180 degrees.
        # Front shield holes share the SMA ground fingers. J1 has no stencil.
        offset,span,gap=(1.4,'4.8 1.2',2.55) if SMA_ONLY else (1.6,'4.4 1.3',2.54)
        for i,v,layer in [(1,gap,'F'),(2,-gap,'F'),(3,-gap,'B'),(4,gap,'B'),(5,0,'F')]:
            net='' if lib else f'(net {number(ns[i-1])} "{ns[i-1]}")'
            gap_rule='(clearance .3125)' if i==5 and not SMA_ONLY else ''
            s.append(f'(pad "{i}" smd rect (at {offset} {v} {a}) (size {span}) {gap_rule} (layers "{layer}.Cu" "{layer}.Mask") {net})')
    if k=='MSK12C02':
        for u in (-1.5,1.5):
            s.append(f'(pad "" np_thru_hole circle (at {u} 0)(size .9 .9)(drill .9)(layers "*.Cu" "*.Mask"))')
    w,h={'27nH':(1.80,1.12),'82nH':(1.80,1.12),'MSK12C02':(6.8,2.8),'npn':(1.3,2.95),'and2':(1.25,2.05),'ldo':(1.65,2.95),'gate':(1.65,2.95),'clip':(16.12,21.21),'sma':(6,6),'10u':(2,1.25)}.get(k,(1.6,.8))
    s.append(f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) (stroke (width .1) (type default)) (fill none) (layer "{side}.Fab"))')
    cx,cy={'MSK12C02':(4.4,2.75),'npn':(1.68,1.55),'and2':(1.55,1.25),'ldo':(2.03,1.68),'gate':(2.03,1.68),'clip':(10.35,12.08),'sma':(3.9,4.15),'10u':(1.68,.87)}.get(k,(1.45,.63))
    if k=='clip':
        # Combine the circular cell region, side flanges and narrow solder tabs.
        pts=[(-3.2,-cy),(3.2,-cy),(3.2,-10.95),(8.35,-10.95),(8.35,-6.5),(cx,-4),(cx,4),(8.35,6.5),(8.35,10.95),(3.2,10.95),(3.2,cy),(-3.2,cy),(-3.2,10.95),(-8.35,10.95),(-8.35,6.5),(-cx,4),(-cx,-4),(-8.35,-6.5),(-8.35,-10.95),(-3.2,-10.95)]
        path=' '.join(f'(xy {x} {y})' for x,y in pts)
        s.append(f'(fp_poly (pts {path})(stroke(width .05)(type default))(fill none)(layer "F.CrtYd"))')
    else:
        s.append(f'(fp_rect (start {-cx} {-cy}) (end {cx} {cy}) (stroke (width .05) (type default)) (fill none) (layer "{side}.CrtYd"))')
    if k in ('gate','and2','ldo','npn'):
        dot=-1.95 if not lib else 1.95
        s.append(f'(fp_circle (center {1.92 if k=='npn' else 1.3} {dot}) (end {2.07 if k=='npn' else 1.45} {dot}) (stroke (width .1) (type default)) (fill solid) (layer "{side}.SilkS"))')
    return '\n'.join(s)+')'
b=['''(kicad_pcb (version 20221018) (generator pp417)
 (general (thickness 1.6)) (paper "A4")
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (34 "B.Paste" user) (35 "F.Paste" user)
 (36 "B.SilkS" user) (37 "F.SilkS" user)
 (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user)
 (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user))
 (setup (pad_to_mask_clearance 0)(aux_axis_origin 99.4 105.5))
 (gr_rect (start 99.4 80) (end 130.55 105.5) (stroke (width .05) (type default)) (fill none) (layer "Edge.Cuts"))''']
for i,n in enumerate(nets): b.append(f'(net {i} "{n}")')
for r in parts:
    b.append(fptext(r))
    write(PCB/'PP417.pretty'/(catalog[parts[r][0]][3]+'.kicad_mod'),fptext(r,True))
write(PCB/'fp-lib-table','(fp_lib_table (version 7) (lib (name "PP417")(type "KiCad")(uri "${KIPRJMOD}/PP417.pretty")(options "")(descr "Rev Y")))')
for i,(x,y) in enumerate(holes,1):
    b.append(f'''(footprint "Hole" (layer "F.Cu") (at {x+99.4} {y+80}) (attr exclude_from_pos_files exclude_from_bom board_only)
    (fp_text reference "H{i}" (at 0 0) (layer "F.Fab") hide (effects(font(size 1 1)(thickness .15))))
    (pad "" np_thru_hole circle (at 0 0)(size 2.3 2.3)(drill 2.3)(layers "*.Cu" "*.Mask")))''')
def silk(text,x,y,side='B',size=.82):
    mir='(justify mirror)' if side=='B' else ''
    b.append(f'(gr_text "{text}" (at {x+100} {y+80}) (layer "{side}.SilkS") (effects(font(size {size} {size})(thickness .13)){mir}))')
silk('PP417  Y',9.8,2,'F')
silk('CR2032',8.8,21.2,'F')
silk('+ UP',6.4,22.8,'F')
silk('J1',3.5,7.35,'F')


silk('SW1',11,24.7)
silk('Q1',11.41,10.12,size=.8)

silk('U3',20.6,14.1)
silk('ON',14.25,20.65)
silk('U4',19.3,20.7)
silk('C13',16.9,20.65)
for r,(x,y) in zip(parts,[(25.2,13.75),(14.1,5.35),(16.45,12.72),(24.5,3.7),(28.6,6.1),(17.7,9.7),(21.75,4.6),(1.65,17.7),(7.4,20.05),(26.7,19.1),(14.2,18.45),(8.1,17.25),(3.55,8.32),(25.2,2.1),(17.8,2.25),(12.05,6.15),(25.6,22.6),(8.1,8.25),(10.15,8.1),(14.2,17.5),(10.55,6.75)]):
    if r in ('R5','R7','C11','U3'): continue
    silk(r,x-1.4 if x>=23 else x,y,'B',.8)
# Fast path on B.Cu from U3.4 to shared OUT.
tap=5.15 if SMA_ONLY else 4.84
if SMA_ONLY:
    track('OUT',(2.1,12.4),(tap,12.4),w=.55,side='F')
    via('OUT',tap,12.4)
    for v in (9.85,14.95):via(P,6.05,v)
    track('OUT',(tap,12.4),(6,12.4),w=.55)
else:
    track('OUT',(3.5,12.4),(4.84,12.4),(6,12.4),w=.55)
track('MATCH',(7.7,12.4),(8.5,12.4),(9.35,12.4),w=.48)
track('MATCH',(8.5,12.4),(7.75,13.65),w=.35)
track('MATCH',(8.5,12.4),(8.5,11.15),w=.35)
track('MID',(11.05,12.4),(11.05,13.75),(11.87,13.75),(12.32,13.30),w=.28)
track('MID',(11.05,13.75),(11.05,15.1),w=.3)
track('AC',(9.35,13.75),(9.35,15.1),(9.35,16.8),w=.3)
track('PIN',(12.85,11.06),(13.61,12.21),(13.61,13.38),w=.3)
track('DRV',(13.61,15.08),(13.6,15.40),(12.9,16.10),(12.1,16.90),(11.05,16.8),w=.30)
track('DRV',(12.1,18.5),(12.1,16.9),w=.3)
track(P,(10.4,18.5),(10.2,17.75),w=.3)
track(P,(12.32,15.00),(12.32,15.6),(11.97,15.95),(10.2,15.95),(10.2,17.75),(8.6,17.75),(8.6,16.4),(8.2,16.4),(7.75,15.35),w=.2)
track('PIN',(12.85,11.06),(12.12,11.45),(11.25,10.95),(9.87,10.95),w=.30)
track(P,(8.5,9.45),(8.7,9.25),(9.87,9.25),(11.25,9.25),(12.55,9.25),w=.35)
track('OUT',(tap,12.4),(tap,16.10),(4.45,16.60),(3.45,16.60),w=.2)
track('OUT',(tap,16.10),(5.4,16.55),(5.4,17),(5.4,18.4),(5.85,18.85),(6.55,18.85),w=.2)
track('EN',(8.25,18.85),(9.1,19.7),(27,19.7),(28.35,18.65),(28.35,17.5),(28.35,11.65),(27.2,10.5),(26.1,10.5),w=.2)
track('TIME',(25.65,5.7),(26.6,5.7),(27.7,6.8),(28.25,7.8),(27.25,9.15),(26.85,9.55),(26.1,9.55))
track('CLK',(23.5,11.45),(21.1,11.45),(18.95,11.45),(20.20,12.7),(20.20,14.15),(19.3375,14.15))
track('CLK',(21.1,11.45),(21.1,9.26),(21.62,8.74),(21.62,6.55),(23.95,5.7),w=.18)
track('DELAY',(19.1,6.5),(19.97,6.5),(20.75,6.5))
track('DELAY',(19.97,6.5),(19.97,8.75),(18.95,9.75),w=.18)
track('INV',(16.5,7.45),(16.5,9.5),(16.5,10.20),(17.7,11.40),(17.7,11.8625),(19.3375,13.5))
# Positive rail is the coax reference. Short local connections to F.Cu.
track(P,(12.55,9.05),(13.1,8.78),w=.28)
track('BASE',(14.8,8.78),(14.85,10.11),w=.28)
track('BASE',(14.85,10.11),(16.2,11.46),(16.2,11.51),w=.22)
track(P,(17.6625,13.5),(18.50,13.5),(18.50,15.55),(17.50,16.45),w=.20)
track('LOGIC',(16.2,13.21),(16.2,14.26),(16.74,14.80),(17.6625,14.8))
track(N,(19.3375,14.8),(19.2,15.45),(19.2,16.45),w=.32)
track(P,(12.55,9.25),(12.55,9.05),(12.6,7.18),w=.38)
track(P,(16.5,5.55),(16.5,4.15),(16.95,3.7),w=.38)
track(P,(23.8,9.55),(23.8,8.05),(23.9,7.65),w=.38)
track(P,(7.75,15.35),(7.4,16.65),w=.35)
via(P,7.4,16.65)
# DBV pin 1 IN, 2 VEE, 3 enable tied high, 4 NC allowed to VEE, 5 SHIELD.
track('VIN',(13.05,21.75),(16.16,21.7),(18,21.75),w=.32)
track('VIN',(18,21.75),(17.14,22.05),(17.14,23.2),(17.82,23.65),(18,23.65),w=.18)
track(N,(16.16,23.7),(16.16,24.72),(18.9,24.72),(19.3,24.32),(19.3,22.7),(18,22.7),w=.30)
track(N,(19.3,22.7),(19.3,21.75),(20.6,21.75),(22.30,21.7),w=.32)
via(N,19.3,21.75)
track(P,(20.6,23.65),(22.30,23.7),w=.45)
# Raw cell positive stays separate from the switched SHIELD plane.
track('BAT_P',(10.05,21.75),(10.05,22.72),w=.32)
via('BAT_P',10.05,22.72)
track('BAT_P',(10.05,22.72),(13.2,22.72),(13.585,23.235),(17.9,23.235),(26.9,23.235),(26.9,20.4),(29.25,16.1),(29.25,6.4),(26.9,2.1),(26.9,1.265),(17.9,1.265),w=.32,side='F')
# All vias within the cell footprint are negative, even if tenting fails.
for x,y,u,v in [(14.85,12.01,14.85,13.35),(19.2,16.45,19.35,17.4),(14.3,7.18,14.3,6.15),
                (18.65,3.7,19.7,3.7),(19.1,7.45,19.1,8.45),
                (20.75,8.2,20.45,9.47),(25.6,7.65,26.6,7.65),
                (26.1,11.45,26.1,12.45),(28.25,9.50,28.35,10.62),
                (26.65,17.5,25.6,17.5),
                (3.45,18.30,3.45,18.95)]:
    track(N,(x,y),(u,v),w=.35)
    via(N,u,v)
track(N,(3.45,18.95),(3.9,18.5),(10,18.5),side='F',w=.35)
# All probe locations use the original routing grid, as in track().
testpoints=[
 ('BAT_P',11.5,20.65,1.0,12.7,20.6),
 ('VEE',25.6,15.5,1.35,27.1,15.5),
 ('SHIELD',21.6,15.5,1.6,21.6,16.95),
 ('EN',21.0,19.7,1.15,21.75,19.0),
 ('TIME',25.75,3.50,1.05,27.25,3.5),
 ('CLK',20.7,11.45,.85,20.7,12.6),
 ('DELAY',20.63,5.00,.72,21.35,3.35),
 ('INV',16.5,9.25,.8,16.04,8.48),
 ('DRV',12.90,16.10,.74,14.22,16.10),
 ('SHIELD',15.75,16.35,1.35,15.75,17.8)]
track('BAT_P',(11.5,20.65),(11.0,20.65),(10.05,21.75),w=.32)
track(N,(25.6,15.5),(25.6,17.5),w=.32)
track('TIME',(26.6,5.7),(25.75,3.50))
track('DELAY',(20.75,6.5),(20.63,5),w=.18)
points=[]
for i,(n,x,y,d,lx,ly) in enumerate(testpoints,1):
    x-=1.4 if x>=22.35 else 0
    lx-=1.4 if lx>=22.35 else 0
    points.append([f'TP{i}',n,round(30.55-x,3),y,d])
    b.append(f'''(footprint "Probe" (layer "B.Cu") (at {xy(x+100,y+80)}) (attr exclude_from_pos_files exclude_from_bom board_only)
     (fp_text reference "TP{i}" (at 0 0) (layer "B.Fab") hide (effects(font(size .6 .6)(thickness .1))(justify mirror)))
     (pad "1" smd circle (at 0 0)(size {d} {d})(layers "B.Cu" "B.Mask")(net {number(n)} "{n}")))''')
    silk(str(i) if n!=P else 'G',lx,ly,'B',.8)
with (ROOT/'docs/probes.csv').open('w',newline='') as fp:
    csv.writer(fp,lineterminator='\n').writerows([['ID','Net','Bottom_left_to_right_mm','From_top_mm','Diameter_mm'],*points])


def plane(net,side,pts,priority=1):
    coords=' '.join(f'(xy {x+100} {y+80})' for x,y in pts)
    b.append(f'''(zone (net {number(net)}) (net_name "{net}") (layer "{side}.Cu") (hatch edge .5)
    (priority {priority})(connect_pads yes (clearance .23))(min_thickness .2)
    (fill yes (thermal_gap .3)(thermal_bridge_width .3)) (polygon(pts {coords})))''')
frame=[(-.28,.32),(30.23,.32),(30.23,25.18),(-.28,25.18)]
plane(P,'F',frame)
plane(P,'B',frame)
plane(N,'F',[(7.9,2.65),(27.75,2.65),(27.75,22.15),(7.9,22.15)],2)
write(PCB/'pulser-417.kicad_pcb','\n'.join(b)+')')
pro={'board':{'design_settings':{'rules':{'min_clearance':.18,'min_track_width':.18,'min_copper_edge_clearance':.25,'min_via_diameter':.55,'min_through_hole_diameter':.3}}},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.6,'via_drill':.3,'priority':0}]},'meta':{'filename':'pulser-417.kicad_pro','version':1}}
write(PCB/'pulser-417.kicad_pro',json.dumps(pro,indent=2))
