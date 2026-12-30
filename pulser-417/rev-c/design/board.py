"""Generate PCB and the matching custom footprint library for Rev C."""
from parts import *

def track(net,*points,w=.25,side='B'):
    for (x,y),(u,v) in zip(points,points[1:]):
        b.append(f'(segment (start {xy(x+100,y+80)}) (end {xy(u+100,v+80)}) (width {w}) (layer "{side}.Cu") (net {number(net)}))')
def via(net,x,y):
    if net==P: assert math.hypot(x-19.3,y-12.4)>10.6
    b.append(f'(via (at {xy(x+100,y+80)}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {number(net)}))')
def fptext(r,lib=False):
    k,ns,x,y,ang=parts[r]
    fp=catalog[k][3]
    side='F' if k in ('clip','lemo') or lib else 'B'
    mir=' (justify mirror)' if side=='B' else ''
    a=0 if lib else ang
    loc='' if lib else f'(at {xy(x+96.2,y+80)} {a}) (tstamp {uid(r+"fp")}) (path "/{uid(r)}")'
    name=fp if lib else 'PP417:'+fp
    s=[f'(footprint "{name}" (layer "{side}.Cu") {loc} (attr smd)']
    if k=='lemo':
        s[0]=s[0].replace('(attr smd)','(attr through_hole)')
        s.append('(model "${KICAD10_3DMODEL_DIR}/Connector_Coaxial.3dshapes/LEMO-EPL.00.250.NTN.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 180)))')
    if SMA_BUILD:
        if k=='lemo' and not lib:
            s.pop()  # no mechanical model at the unpopulated position
            s[0]=s[0].replace('attr through_hole','attr through_hole dnp')
        model={'CR2032_3034TR':'${KIPRJMOD}/BT1.step','BWSMA_KE_P001':'${KIPRJMOD}/J1.step',
               'R0603':'Resistor_SMD.3dshapes/R_0603_1608Metric.step',
               'C0603':'Capacitor_SMD.3dshapes/C_0603_1608Metric.step',
               'C0805':'Capacitor_SMD.3dshapes/C_0805_2012Metric.step',
               'SOT23_5':'Package_TO_SOT_SMD.3dshapes/SOT-23-5.step'}.get(fp)
        if model:
            if k not in ('sma','clip'):model='${KICAD10_3DMODEL_DIR}/'+model
            rot=180 if k=='gate' else 0
            s.append(f'(model "{model}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {rot})))')
    if not lib:
        mpn,code,brand,_=catalog[k]
        for key,val in [('MPN',mpn),('LCSC',code),('Manufacturer',brand),('Datasheet',source(k))]:
            s.append(f'(property "{key}" "{val}")')
    for field,v,dy in [('reference','REF**' if lib else r,-1),('value',fp if lib else value(k),1)]:
        s.append(f'(fp_text {field} "{v}" (at 0 {dy} {a}) (layer "{side}.Fab") hide (effects (font (size .7 .7) (thickness .11)){mir}))')
    for i,(u,v,w,h,layer,paste) in enumerate(padlist(fp),1):
        if lib and k not in ('clip','lemo'):
            v=-v
            layer='B' if layer=='F' else 'F'
        stencil=f'"{layer}.Paste"' if paste else ''
        net='' if lib else f'(net {number(ns[i-1])} "{ns[i-1]}")'
        if k=='lemo':
            s.append(f'(pad "{i}" thru_hole circle (at {xy(u,v)}) (size {w} {h})(drill .85)(layers "*.Cu" "*.Mask") {net})')
            continue
        s.append(f'(pad "{i}" smd rect (at {xy(u,v)} {a}) (size {w} {h}) (layers "{layer}.Cu" "{layer}.Mask" {stencil}) {net})')
    w,h={'gate':(1.65,2.95),'clip':(16.12,21.21),'lemo':(7,7),'sma':(4,6.5),'10u':(2,1.25)}.get(k,(1.6,.8))
    s.append(f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) (stroke (width .1) (type default)) (fill none) (layer "{side}.Fab"))')
    cx,cy={'gate':(2.03,1.68),'clip':(10.35,12.08),'lemo':(3.65,3.65),'sma':(2.25,3.55),'10u':(1.68,.87)}.get(k,(1.45,.63))
    if k=='clip':
        # Combine the circular cell region, side flanges and narrow solder tabs.
        pts=[(-3.2,-cy),(3.2,-cy),(3.2,-10.95),(8.35,-10.95),(8.35,-6.5),(cx,-4),(cx,4),(8.35,6.5),(8.35,10.95),(3.2,10.95),(3.2,cy),(-3.2,cy),(-3.2,10.95),(-8.35,10.95),(-8.35,6.5),(-cx,4),(-cx,-4),(-8.35,-6.5),(-8.35,-10.95),(-3.2,-10.95)]
        path=' '.join(f'(xy {x} {y})' for x,y in pts)
        s.append(f'(fp_poly (pts {path})(stroke(width .05)(type default))(fill none)(layer "F.CrtYd"))')
    else:
        s.append(f'(fp_rect (start {-cx} {-cy}) (end {cx} {cy}) (stroke (width .05) (type default)) (fill none) (layer "{side}.CrtYd"))')
    if k=='gate':
        dot=-1.95 if not lib else 1.95
        s.append(f'(fp_circle (center 1.3 {dot}) (end 1.45 {dot}) (stroke (width .1) (type default)) (fill solid) (layer "{side}.SilkS"))')
    return '\n'.join(s)+')'
b=['''(kicad_pcb (version 20221018) (generator pp417)
 (general (thickness 1.6)) (paper "A4")
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (34 "B.Paste" user) (35 "F.Paste" user)
 (36 "B.SilkS" user) (37 "F.SilkS" user)
 (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user)
 (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user))
 (setup (pad_to_mask_clearance 0)(aux_axis_origin 96.2 104.8))
 (gr_rect (start 96.2 80) (end 131.9 104.8) (stroke (width .05) (type default)) (fill none) (layer "Edge.Cuts"))''']
for i,n in enumerate(nets): b.append(f'(net {i} "{n}")')
for r in parts:
    b.append(fptext(r))
    write(PCB/'PP417.pretty'/(catalog[parts[r][0]][3]+'.kicad_mod'),fptext(r,True))
write(PCB/'fp-lib-table','(fp_lib_table (version 7) (lib (name "PP417")(type "KiCad")(uri "${KIPRJMOD}/PP417.pretty")(options "")(descr "Rev C")))')
for i,(x,y) in enumerate(holes,1):
    b.append(f'''(footprint "Hole" (layer "F.Cu") (at {x+96.2} {y+80}) (attr exclude_from_pos_files exclude_from_bom board_only)
    (fp_text reference "H{i}" (at 0 0) (layer "F.Fab") hide (effects(font(size 1 1)(thickness .15))))
    (pad "" np_thru_hole circle (at 0 0)(size 2.3 2.3)(drill 2.3)(layers "*.Cu" "*.Mask")))''')
def silk(text,x,y,side='B',size=.82):
    mir='(justify mirror)' if side=='B' else ''
    b.append(f'(gr_text "{text}" (at {x+100} {y+80}) (layer "{side}.SilkS") (effects(font(size {size} {size})(thickness .13)){mir}))')
silk('PP417  C',9.8,2,'F')
silk('CR2032',8.8,21.2,'F')
silk('+ UP',8.8,22.8,'F')
silk('J1 SMA',-.4,7,'B')
silk('J2 LEMO',4,7.45,'F')
silk('SHIELD = BAT+',16,22.6)
for r,(x,y) in zip(parts,[(24.8,13.35),(14.1,5.35),(13.3,14.3),(24.8,4.3),(29.4,6.55),(17.7,9.7),(21.3,4.7),(1.65,17.7),(7.4,20.05),(26.7,19.1),(10.2,11.0),(9.85,14.8),(8.15,11),(27.6,5.6),(17.8,2.25),(12.55,6.9),(13.2,18.4)]):
    silk(r,x,y,'B',.8)
# Fast path on B.Cu from U3.4 to shared OUT. J2 signal taps the J1 trace.
track('OUT',(-1.5,12.4),(4.2,12.4),(6,12.4),w=.55)
track('MATCH',(7.7,12.4),(8.5,12.4),(9.35,12.4),w=.48)
track('MATCH',(8.5,12.4),(8.5,13.65),w=.35)
track('DRV',(11.05,12.4),(12.55,12.4),w=.45)
track('OUT',(4.2,12.4),(4.2,15.4),(3.45,16.15),w=.2)
track('OUT',(3.45,16.15),(4.55,16.15),(5.4,17),(5.4,18.4),(5.85,18.85),(6.55,18.85),w=.2)
track('EN',(8.25,18.85),(9.4,20),(27,20),(28.35,18.65),(28.35,17.5),(28.35,11.65),(27.2,10.5),(26.1,10.5),w=.2)
track('TIME',(25.65,5.7),(26.6,5.7),(27.7,6.8),(27.7,8.2),(27.7,9),(27.15,9.55),(26.1,9.55))
track('CLK',(23.5,11.45),(22.35,11.45),(18.95,11.45),(15.15,11.45))
track('CLK',(22.35,11.45),(22.35,6.5),(23.15,5.7),(23.95,5.7))
track('DELAY',(19.1,6.5),(20.05,6.5),(21,6.5))
track('DELAY',(20.05,6.5),(20.05,8.75),(18.95,9.75))
track('INV',(16.5,7.45),(16.5,9.5),(15.85,10.5),(15.15,10.5))
# Positive rail is the coax reference. Short local connections to F.Cu.
track(P,(12.55,10.5),(12.55,9.05),(12.6,8.6),w=.38)
track(P,(16.5,5.55),(16.5,4.15),(16.95,3.7),w=.38)
track(P,(23.5,9.55),(23.5,8.05),(23.9,7.65),w=.38)
for x,y,u,v in [(8.5,15.35,8.5,16.4),(19.3,1.415,15.5,1.415),(19.3,23.385,15.5,23.385)]:
    track(P,(x,y),(u,v),w=.35,side='F' if x==19.3 else 'B')
    via(P,u,v)
for x in (-2.75,-1.3,.1):
    for y in (8.5,16.3): via(P,x,y)
# All vias within the cell footprint are negative, even if tenting fails.
for x,y,u,v in [(15.15,12.4,15.15,13.4),(14.3,8.6,14.3,7.6),
                (18.65,3.7,19.7,3.7),(19.1,7.45,19.1,8.45),
                (21,8.2,21,9.2),(25.6,7.65,26.6,7.65),
                (26.1,11.45,26.1,12.45),(29.4,8.2,30.4,8.2),
                (14.2,16.7,15.45,16.7),(26.65,17.5,25.6,17.5),
                (3.45,17.85,3.45,18.95)]:
    track(N,(x,y),(u,v),w=.35)
    via(N,u,v)
track(N,(3.45,18.95),(3.9,18.5),(10,18.5),side='F',w=.35)
def plane(net,side,pts,priority=1):
    coords=' '.join(f'(xy {x+100} {y+80})' for x,y in pts)
    b.append(f'''(zone (net {number(net)}) (net_name "{net}") (layer "{side}.Cu") (hatch edge .5)
    (priority {priority})(connect_pads yes (clearance .23))(min_thickness .2)
    (fill yes (thermal_gap .3)(thermal_bridge_width .3)) (polygon(pts {coords})))''')
frame=[(-3.48,.32),(31.58,.32),(31.58,24.48),(-3.48,24.48)]
plane(P,'F',frame)
plane(P,'B',frame)
plane(N,'F',[(9,2.65),(30.95,2.65),(30.95,22.15),(9,22.15)],2)
write(PCB/'pulser-417.kicad_pcb','\n'.join(b)+')')
pro={'board':{'design_settings':{'rules':{'min_clearance':.18,'min_track_width':.18,'min_copper_edge_clearance':.25,'min_via_diameter':.55,'min_through_hole_diameter':.3}}},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.6,'via_drill':.3,'priority':0}]},'meta':{'filename':'pulser-417.kicad_pro','version':1}}
write(PCB/'pulser-417.kicad_pro',json.dumps(pro,indent=2))
