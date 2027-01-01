"""Geometry review of the 2-up assembly proposal. No manufacturing layers."""
from pathlib import Path
import csv
p=Path(__file__).parent
pads=list(csv.DictReader((p.parent/'bench/points.csv').open(encoding='utf8')))
assert len(pads)==15
w,h,rail=144,64,10
height=2*(h+rail)
assert 70<=min(w,height) and max(w,height)<=250 and rail>=5
cuts=[rail,rail+h,rail+2*h]
fids=[(10,5),(134,5),(10,143)]
for x,y in fids:
    assert min(x,w-x,y,height-y,*[abs(y-t) for t in cuts])>=4.35
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 730"><rect width="960" height="730" fill="#f6f9fb"/>']
def label(x,y,msg,sz=17,col='#17334b'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-family="Arial,sans-serif" font-weight="600" fill="{col}">{msg}</text>')
label(40,42,'HV 01    /    STANDARD PCBA     •     2-UP REVIEW',23)
parts.append('<g transform="translate(40 78) scale(4)"><rect width="144" height="148" fill="#95b2bd"/>')
gaps=[]
for i,offset in enumerate(cuts[:2]):
    parts.append(f'<rect y="{offset}" width="144" height="64" fill="#124953"/>')
    for r in pads:
        x,y=int(r['x_mm'])-8,116-int(r['y_mm'])
        gap=min(y,h-y,x,w-x)-.75
        gaps.append(gap)
        parts.append(f'<circle cx="{x}" cy="{y+offset}" r=".75" fill="{"#ffd07a" if int(r["ref"][2:])>12 else "#b7f6ee"}"/>')
    label(74,offset+31,f'UNIT 0{i+1}',5,'#ffffff')
    label(74,offset+38,'144 × 64 mm',4,'#b1eee4')
for y in cuts:parts.append(f'<path d="M0 {y}h144" stroke="#ffd68f" stroke-width=".55" stroke-dasharray="2,1"/>')
for x,y in fids:parts.append(f'<circle cx="{x}" cy="{y}" r="1" fill="#fff"/><circle cx="{x}" cy="{y}" r=".5" fill="#182933"/>')
parts.append('</g>')
assert min(gaps)>=.4
for j,(a,b) in enumerate([('Panel   /   144 × 148 mm','Two identical boards'),('Rail   /   10 mm each','Top and bottom'),('Three fiducials','Ø1 mm Cu   /   Ø2 mm mask'),('Horizontal V-cuts','y = 10, 74, 138 mm'),('Test pads   /   15 per unit',f'Min. edge gap   {min(gaps):g} mm'),('Open review','Tooling, USB overhang, HV')]):
    label(652,120+94*j,a,18);label(652,148+94*j,b,16,'#356373')
label(40,706,'PROPOSAL ONLY    /    NO FABRICATION DATA    /    NO ACTIVE COMPONENTS SHOWN',16,'#9b441c')
(p/'panel.svg').write_text(''.join(parts)+'</svg>',encoding='utf8')
print(len(gaps),min(gaps))
