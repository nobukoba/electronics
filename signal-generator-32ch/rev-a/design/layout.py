"""Generate annotated placement and case lid feasibility views in PCB coordinates."""
import csv,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
start='<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="970" viewBox="-10 -14 110 97"><rect x="-10" y="-14" width="110" height="97" fill="#f4f6fa"/>'
def rect(x,y,w,h,c,r=.3):return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def label(x,y,t,c='#122d46',s=1.55):return f'<text x="{x}" y="{y}" font-size="{s}" text-anchor="middle" font-family="Arial,sans-serif" fill="{c}">{t}</text>'
def holes():return ''.join(rect(x,y,2.2,2.2,'#f4f6fa',1.1) for x in [4,86] for y in [4,68])
a=start+label(45,-8,'SG32    /    REV A     •     PLACEMENT STUDY',s=2.7)+rect(45,36,90,72,'#10465a',.1)+holes()
a+=label(12.5,-4.6,'J3    5 V DC')+label(29.5,-2,'J2    USB-C')+label(73,-2,'90 × 72 mm    /    TOP')
dims={'U1':(15,15),'U2':(10,10),'U7':(6,5),'U8':(6,5),'U9':(6,5),'Y2':(3.2,2.5),'FB':(2.4,1),'U3':(6,5),'J1':(58.31,17.4),'J2':(9,7.5),'J3':(9,14.4),'Y1':(3.2,2.5),'L':(4,4),'D':(3,3),'U':(3,3)}
for row in csv.DictReader(open('assembly/CPL-A-DRAFT.csv')):
    r=row['Designator'];x=float(row['Mid X']);y=72-float(row['Mid Y'])
    w,h=dims.get(r,dims.get(r[0],(2.4,1)))
    if r=='J1':y+=3.9
    if int(row['Rotation'])%180:w,h=h,w
    a+=rect(x,y,w,h,'#d9b376' if r[0] in 'CR' else '#071e30')
    if r[0] not in 'CR':a+=label(x,y+.4,{'U2':'FT2232HL','U7':'93LC56','U1':'Spartan-7','J1':'J1    KEL HAND FIT   /   68 contacts'}.get(r,r),'white',1.7 if r in ['J1','U1'] else 1.1)
import json
for ref,p,n,x,y,*_ in json.loads(Path('design/copper.json').read_text())['pads']:
    if ref.startswith('TP'):a+=rect(x,y,1,1,'#fed47f',.5)
for x,y,t in [(6,13,'1.0 V'),(10,26,'1.8 V'),(10,40,'2.5 V'),(79,17,'TEST'),(55,7,'SPI FLASH'),(76,35,'125 MHz'),(45,53,'32 LVDS pairs    /    see lvds.pdf'),(45,56,'CH31                                     CH0')]:a+=label(x,y,t,'#acf1ed')
a+=label(45,79,'Approximate bodies   •   Connector mapping provisional   •   Not for fabrication')
Path('pcb/placement.svg').write_text(a+'</svg>',encoding='utf8')
a=start+label(45,-9,'SG32    /    Q18 LID PLAN     •     2.4 mm PA12',s=2.45)+rect(45,36,95,77,'#cad7df',2)+holes()
for y in [29.15,36.85]:
    for i in range(8):a+=rect(45+(i-3.5)*4.7,y,3.2,6,'#12354c',1.6)

# Case coordinates from the left when looking at the outside of the rear wall.
cpl={row['Designator']:row for row in csv.DictReader(open('assembly/CPL-A-DRAFT.csv'))}
dc_x=float(cpl['J3']['Mid X'])
rear_x=95-(dc_x+2.5)
usb_x=95-(float(cpl['J2']['Mid X'])+2.5)
assert abs(usb_x-rear_x)>5+6 and dc_x-4>3+5
assert abs((72-float(cpl['J3']['Mid Y']))-7.2+3)<1e-6
a+=label(29.5,3,'USB-C')+label(dc_x,3,'DC 5 V')
a+=rect(45,73.5,70,2,'#105653')+label(45,70,'KEL 68   /   70 mm opening')+label(45,79,'16 slots    /    6 × 3.2 mm    /    pitch 4.7 mm    /    clearance study only')
Path('case/lid.svg').write_text(a+'</svg>',encoding='utf8')
a=start.replace('-10 -14 110 97','-7.5 -14 110 97').replace('x="-10"','x="-7.5"')
a+=label(47.5,-8,'SG32    /    REAR PANEL     •     EXTERNAL VIEW',s=2.65)
a+=rect(47.5,15,95,30,'#1a2f40',2)
def ring(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
a+=rect(rear_x,16.65,11,14.7,'#8597a5',.45)+rect(rear_x,16,9,11,'#09131a')
for r,c in [(3.25,'#5a6872'),(2.9,'#050a0d'),(1,'#dfb468')]:
    a+=ring(rear_x,15,r,c)
a+=label(rear_x,6,'5 V DC ONLY','#ffffff',2.15)+label(rear_x,27,'CENTER +','#ffca7e',1.95)
a+=rect(usb_x,19.5,16,9,'#101923',.45)+rect(usb_x,20,9,3.4,'#c4cfd6',1.6)+rect(usb_x,20,8,2.6,'#071621',1.2)+rect(usb_x,20,5.8,.55,'#86aeb8')
a+=label(usb_x,10,'USB-C','#ffffff',2.25)+label(usb_x,13.5,'JTAG  /  UART','#95e0dd',1.7)
a+=label(47.5,36,'95 × 30 mm    /    provisional    /    DC axis 80 mm from left, 15 mm above base',s=1.85)
a+=label(47.5,45,'J3    /    PJ-102AH     •     PCB MOUNT     •     TOP VIEW',s=2.4)
a+=rect(46,62,36,20,'#155160')+rect(46,56.2,9,14.4,'#132330')
for x,y,t,c in [(46,62.7,'1   +5 V','#ffc26b'),(46,56.7,'2   GND','#99cfed'),(41.3,59.7,'3   NC','#c1d2e0')]:
    a+=rect(x,y,1 if x<46 else 2,2 if x<46 else 1,c,.5)
    a+=label(34 if x<46 else 57,y+.6,t,c,1.7)
a+=label(47.5,77,'5.5 × 2.1 mm plug    /    3 mm overhang    /    verify fit before manufacture',s=1.85)
Path('case/rear.svg').write_text(a+'</svg>',encoding='utf8')
