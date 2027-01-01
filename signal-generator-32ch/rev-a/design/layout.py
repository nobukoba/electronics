"""Generate annotated placement and case lid feasibility views in PCB coordinates."""
import csv,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
start='<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="970" viewBox="-10 -14 110 97"><rect x="-10" y="-14" width="110" height="97" fill="#f4f6fa"/>'
def rect(x,y,w,h,c,r=.3):return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def label(x,y,t,c='#122d46',s=1.55):return f'<text x="{x}" y="{y}" font-size="{s}" text-anchor="middle" font-family="Arial,sans-serif" fill="{c}">{t}</text>'
def holes():return ''.join(rect(x,y,2.2,2.2,'#f4f6fa',1.1) for x in [4,86] for y in [4,68])
a=start+label(45,-8,'SG32    /    REV A     •     PLACEMENT STUDY',s=2.7)+rect(45,36,90,72,'#10465a',.1)+holes()
a+=label(14,-2,'J3    EXT 5 V')+label(29.5,-2,'J2    USB-C')+label(73,-2,'90 × 72 mm    /    TOP')
dims={'U1':(15,15),'U2':(10,10),'U7':(6,5),'U8':(6,5),'U9':(6,5),'Y2':(3.2,2.5),'FB':(2.4,1),'U3':(6,5),'J1':(58.31,12.6),'J2':(9,7.5),'J3':(7.5,6),'Y1':(3.2,2.5),'L':(4,4),'D':(3,3),'U':(3,3)}
for row in csv.DictReader(open('assembly/CPL-A-DRAFT.csv')):
    r=row['Designator'];x=float(row['Mid X']);y=72-float(row['Mid Y'])
    w,h=dims.get(r,dims.get(r[0],(2.4,1)))
    if r=='J1':y+=1.5
    if r=='J3':x+=1.25
    if int(row['Rotation'])%180:w,h=h,w
    a+=rect(x,y,w,h,'#d9b376' if r[0] in 'CR' else '#071e30')
    if r[0] not in 'CR':a+=label(x,y+.4,{'U2':'FT2232HL','U7':'93LC56','U1':'Spartan-7','J1':'J1    KEL  8831E   /   68 contacts'}.get(r,r),'white',1.7 if r in ['J1','U1'] else 1.1)
import json
for ref,p,n,x,y,*_ in json.loads(Path('design/copper.json').read_text())['pads']:
    if ref.startswith('TP'):a+=rect(x,y,1,1,'#fed47f',.5)
for x,y,t in [(10,12,'1.0 V'),(10,26,'1.8 V'),(10,40,'2.5 V'),(79,17,'TEST'),(55,7,'SPI FLASH'),(76,35,'125 MHz'),(45,53,'32 LVDS pairs    /    see lvds.pdf'),(45,56,'CH31                                     CH0')]:a+=label(x,y,t,'#acf1ed')
a+=label(45,79,'Approximate bodies   •   Connector mapping provisional   •   Not for fabrication')
Path('pcb/placement.svg').write_text(a+'</svg>',encoding='utf8')
a=start+label(45,-9,'SG32    /    LID STUDY     •     2.4 mm PA12',s=2.45)+rect(45,36,95,77,'#cad7df',2)+holes()
for x in [41.15,48.85]:
    for i in range(8):a+=rect(x,16.55+4.7*i,6,3.2,'#12354c',1.6)
a+=rect(14.25,6,10,9,'#12354c')+label(14.25,14,'J3 cable clearance')
a+=label(29.5,3,'USB-C on rear wall')+label(45,70,'KEL opening in front wall')+label(45,79,'16 slots    /    6 × 3.2 mm    /    pitch 4.7 mm    /    clearance study only')
Path('case/lid.svg').write_text(a+'</svg>',encoding='utf8')


