from pathlib import Path
import csv,math,uuid
p=Path(__file__).parent
points=list(csv.DictReader((p/'points.csv').open(encoding='utf8')))
nets=list(dict.fromkeys(r['net'] for r in points))
def uid(tag):return str(uuid.uuid5(uuid.NAMESPACE_URL,'hv01-g/'+tag))
board=['''(kicad_pcb (version 20240108) (generator "hv01")
 (general (thickness 1.6)) (paper "A4")
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (35 "F.Paste" user "F.Paste") (37 "F.SilkS" user "F.Silkscreen") (39 "F.Mask" user) (44 "Edge.Cuts" user) (49 "F.Fab" user))
 (setup (pad_to_mask_clearance 0))
 (net 0 "")
 (gr_rect (start 8 4) (end 152 68) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts"))
 (gr_text "HV01 G  |  TP STUDY ONLY  |  DO NOT FABRICATE" (at 106 36) (layer "F.SilkS") (effects (font (size 1.4 1.4) (thickness 0.24))))''']
for i,n in enumerate(nets,1):board.append(f'(net {i} "{n}")')
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 605"><rect width="1160" height="605" fill="#f4f8fa"/>']
def label(x,y,t,size=16,c='#19374e',a='start'):
    s.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,sans-serif" font-size="{size}" font-weight="600" text-anchor="{a}">{t}</text>')
label(32,44,'HV 01    /    LOW-VOLTAGE TEST POINTS',25)
label(1124,44,'REV G    •    PLACEMENT ONLY',16,'#9c4119','end')
s.append('<rect x="32" y="83" width="646" height="478" rx="8" fill="#123d47"/>')
label(52,112,'REAR   /   USB-C',15,'#a5e7d8')
label(52,535,'FRONT   /   PANEL',15,'#a5e7d8')
label(654,535,'LV DETAIL    •    mm',14,'#a5e7d8','end')
coords=[]
for i,r in enumerate(points):
    ref,n=r['ref'],r['net'];x=int(r['x_mm']);y=int(r['y_mm'])
    assert 10<=x<=150 and 54<=y<=114
    assert all(math.dist((x,y),v)>5 for v in coords);coords.append((x,y))
    board.append(f'''(footprint "HV01:TP_1.5" (layer "F.Cu") (uuid "{uid(ref)}") (at {x} {120-y})
      (property "Reference" "{ref}" (at 0 -1.9 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))
      (property "Value" "{n}" (at 0 1.6 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.1))))
      (attr smd exclude_from_pos_files exclude_from_bom)
      (pad "1" smd circle (at 0 0) (size 1.5 1.5) (layers "F.Cu" "F.Mask") (net {nets.index(n)+1} "{n}") (uuid "{uid(ref+'pad')}")))''')
    X=90+12*(x-15);Y=179+8*(110-y)
    c='#f8cf83' if n=='LV_GND' else '#a1f6e7'
    s.append(f'<circle cx="{X}" cy="{Y}" r="10" fill="{c}"/>')
    label(X,Y-17,ref,14,'white','middle')
    label(716,129+i*29,ref,16,'#007566')
    label(793,129+i*29,n,16)
    label(1111,129+i*29,f'{x} , {y}',15,'#425871','end')
label(716,98,'PAD',14);label(793,98,'NET',14);label(1111,98,'X , Y',14,'#425871','end')
label(716,576,'No exposed high-voltage test pads',16,'#9c4119')
(p/'HV01.pretty').mkdir(exist_ok=True)
(p/'HV01.pretty/TP_1.5.kicad_mod').write_text("""(footprint "TP_1.5" (version 20240108) (generator "hv01") (layer "F.Cu")
  (property "Reference" "REF**" (at 0 -1.9 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (property "Value" "TP_1.5" (at 0 1.6 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.1))))
  (attr smd exclude_from_pos_files exclude_from_bom)
  (pad "1" smd circle (at 0 0) (size 1.5 1.5) (layers "F.Cu" "F.Mask")))""",encoding="utf8")
(p/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "HV01")(type "KiCad")(uri "$'+'{KIPRJMOD}/HV01.pretty")(options "")(descr "HV01 test pad")))',encoding='utf8')
for u,v in [((15,11),(15,39)),((15,39),(15,49)),((15,49),(55,49)),((55,49),(55,45))]:
    board.append(f'(segment (start {u[0]} {u[1]}) (end {v[0]} {v[1]}) (width 0.5) (layer "F.Cu") (net 1) (uuid "{uid(str(u))}"))')
(p/'tp-only.kicad_pcb').write_text('\n'.join(board+[')']),encoding='utf8')
(p/'points.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
