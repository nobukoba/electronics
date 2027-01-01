"""A4 full-size mechanical check. Dimensions in mm. Run after j1.py."""
from pathlib import Path
import csv
import pymupdf as fitz
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'bench/J1-template.csv').open()))
assert len(rows)==68 and rows[0]['provisional_net']=='GND'
doc=fitz.open()
u=72/25.4
p=doc.new_page(width=210*u,height=297*u)
ink=(.06,.16,.23)
teal=(.02,.40,.40)
brass=(.85,.51,.13)
faint=(.89,.94,.95)
white=(1,1,1)
def rect(x,y,w,h,c=ink,f=None):
    p.draw_rect(fitz.Rect(x*u,y*u,(x+w)*u,(y+h)*u),color=c,fill=f,width=.36)
def text(x,y,s,size=9,c=ink,b=False):
    p.insert_text((x*u,y*u),s,fontsize=size,fontname='hebo' if b else 'helv',color=c)
def circle(x,y,r,f=white,c=ink):
    p.draw_circle((x*u,y*u),r*u,color=c,fill=f,width=.35)
def ruler(x,y,w,label):
    for x0 in [x,x+w]:rect(x0-.04,y-1.3,.08,2.6)
    rect(x,y-.03,w,.06)
    text(x+w/2-7,y-1.6,label,8)
text(17,17,'SG32    /    Q18     +     MECHANICAL CHECK',10,teal,True)
text(17,30,'KEL 8831E-068-170L-F',23,ink,True)
text(17,38,'A4    /    1:1    /    Print at actual size, no scaling. Check the 50 mm reference first.',10)
rect(17,45,176,.45,teal,teal)
text(17,57,'01    PCB    /    COMPONENT SIDE',11,teal,True)
ruler(37,69,50,'50 mm')
x0,y0=17,76
rect(x0,y0,90,72,teal)
for x in [4,86]:
    for y in [4,68]:circle(x0+x,y0+y,1.1)
rect(x0+8,y0-3,9,14.4,teal,faint)
rect(x0+25,y0-1,9,7.5,teal,faint)
text(x0+9,y0+5,'DC',7)
text(x0+25.5,y0+4,'USB',7)
rect(x0+37.5,y0+25.5,15,15,teal,faint)
text(x0+41,y0+34,'FPGA',7)
text(116,79,'J1    /    HAND FIT ONLY',10,ink,True)
for i,line in enumerate(['Fit after PCBA, before enclosure.', 'Check latch type and orientation.', 'Square pad at upper right = pin 1.', 'Pins 1-4 are ground.', '68 plated holes, diameter 0.90.', '2 mounting holes, diameter 2.30.', 'Mounting pitch 53.34.', 'PCB thickness 1.50 to 1.80.', 'Do not plug into the receiver', 'until mapping is verified.']):
    text(116,88+i*6,line,9,brass if i>=8 else ink)
rect(x0+15.845,y0+60.7,58.31,17.4,teal)
for x in [18.33,71.67]:circle(x0+x,y0+65.5,1.15)
for row in rows:
    x=x0+float(row['x_mm']);y=y0+float(row['y_mm'])
    if row['J1']=='1':
        rect(x-.63,y-.63,1.26,1.26,brass,brass)
        text(x-1,y-2.6,'1',8,brass,True)
    circle(x,y,.45,brass if row['provisional_net']=='GND' else white)
text(47,159,'CABLE FACES OUT',8,teal,True)
text(17,174,'02    ENCLOSURE    /    FRONT VIEW',11,teal,True)
def housing(y):
    rect(17,y,95,30,ink,faint)
    rect(17,y+24,95,6,teal)
housing(181)
rect(29.5,189.5,70,15.5,teal,white)
rect(35.345,195.5,58.31,7,ink,faint)
ruler(29.5,187,70,'70 mm')
text(119,192,'Opening 70 x 15.5',10,ink,True)
text(119,199,'Front projection approx. 3.6')
text(119,206,'Test both ejectors with cable.')
text(17,227,'03    ENCLOSURE    /    REAR VIEW',11,teal,True)
housing(234)
rect(17+80-5.5,243.3,11,14.7,teal,white)
circle(97,249,3.25)
circle(97,249,1,brass)
rect(72,249,16,9,teal,white)
rect(75.5,252.1,9,3.4)
text(119,244,'USB-C and DC input',10,ink,True)
text(119,251,'5.5 x 2.1 mm, center positive')
text(119,258,'Regulated 5 V only')
rect(17,276,176,.35,teal,teal)
text(17,284,'SG32     /     Q18     /     Reference envelopes only. Do not use this sheet as a drill file.',9,ink,True)
doc.save(root/'assembly/KEL-fit-A4.pdf',garbage=4,deflate=True,no_new_id=True)
