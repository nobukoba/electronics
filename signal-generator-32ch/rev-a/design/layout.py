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
# Panel mount accessory, external rear view reverses the PCB x axis.
dc_x=72.5
rear_x=95-(dc_x+2.5)
usb_x=95-(29.5+2.5)
assert abs(dc_x-86)>7+3 and abs(dc_x-29.5)>7+8
a+=label(29.5,3,'USB-C on rear wall')+label(dc_x,3,'5 V DC on rear wall')
a+=label(45,70,'KEL opening in front wall')+label(45,79,'16 slots    /    6 × 3.2 mm    /    pitch 4.7 mm    /    clearance study only')
Path('case/lid.svg').write_text(a+'</svg>',encoding='utf8')
a=start.replace('-10 -14 110 97','-7.5 -14 110 97').replace('x="-10"','x="-7.5"')
a+=label(47.5,-8,'SG32    /    REAR PANEL     •     EXTERNAL VIEW',s=2.65)
a+=rect(47.5,15,95,30,'#1a2f40',2)
def ring(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
for r,c in [(5.45,'#bac7cf'),(4.9,'#788d99'),(3.97,'#d9e0e3'),(2.85,'#09131a'),(1,'#dfb468')]:
    a+=ring(rear_x,11,r,c)
a+=label(rear_x,21,'5 V DC ONLY','#ffffff',2.25)+label(rear_x,25,'CENTER +','#ffca7e',1.95)
a+=rect(usb_x,21,11,5,'#101923',2)+rect(usb_x,21,9,3.4,'#c4cfd6',1.6)+rect(usb_x,21,8,2.6,'#071621',1.2)+rect(usb_x,21,5.8,.55,'#86aeb8')
a+=label(usb_x,13,'USB-C','#ffffff',2.25)+label(usb_x,16.5,'JTAG  /  UART','#95e0dd',1.7)
a+=label(47.5,36,'95 × 30 mm    /    height provisional    /    DC axis 20 mm from left, 19 mm above base',s=1.85)
a+=label(47.5,46,'INTERNAL HARNESS     •     5.5 × 2.1 mm plug',s=2.4)
for x,t in [(13,'PJ-005A'),(82,'J3   /   XH-2')]:
    a+=rect(x,59,26,16,'#dae6ec',1)+label(x,54.5,t,s=2)
for y,n,m,c in [(59,'1   CENTER','1   EXT5','#c44839'),(63,'2   SLEEVE','2   GND','#142837')]:
    a+=rect(47.5,y,43,.55,c)+label(13,y+.55,n,c,1.8)+label(82,y+.55,m,c,1.8)
a+=label(47.5,72,'Pin 3 isolated    /    no parallel supply    /    verify polarity before connection',s=1.8)
a+=label(47.5,78,'MECHANICAL STUDY     •     NOT FOR FABRICATION','#a74736',1.9)
Path('case/rear.svg').write_text(a+'</svg>',encoding='utf8')
