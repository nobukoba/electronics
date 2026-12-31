"""A3 review drawings for the frozen R1-E model. Coordinates in paper mm."""
import argparse
import hashlib
from math import cos, sin, pi
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, default=root/'drawings')
out = parser.parse_args().out
out.mkdir(exist_ok=True, parents=True)
# Do not silently carry manual dimensions across a CAD revision.
for name, ref in {
    'build.py':'11b135ec5770c12ef5cea3063b8d671ff9f4a3b6',
    '01_frame.step':'89b11c46b6d1c4f410dbbec39c06406ac4fc3f19',
    '02_cover.step':'206f551dee6c8d72412104424de99437ada1d189',
    '03_front.step':'ecec475e2cdf31fd026e1eb8c1e0c66bcee69bf8',
    '04_rear.step':'7cab9529427e22b2586f59765555c330da4ad76b',
    '05_angle.step':'907cb0bdd6a003aebcbb7b5f50eb928bbc387534',
    'R1E.step':'e59acac704b681d82d3adf29d388fe117dfbdb90',
    'R1E_fit.step':'ba3af5cf5deca8af6756b3ad84873b868a3de8a7',
}.items():
    raw = (root/name).read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()!=ref:
        raise ValueError(f'Review drawing dimensions against changed {name}')

pdf = Canvas(str(out/'NIM_R1E_A3.pdf'), pagesize=(420*mm,297*mm), invariant=1)
pdf.setTitle('NIM 1W  /  R1-E  /  Sheet metal review')
ink, dim, faint, pale, red = '#152c3d','#006d80','#8aa2ad','#eaf3f5','#aa3b20'
svg=[]
def path(points,c=ink,w=.36,fill=None):
    p=pdf.beginPath()
    for i,(x,y) in enumerate(points):
        (p.lineTo if i else p.moveTo)(x*mm,(297-y)*mm)
    pdf.setStrokeColor(HexColor(c))
    pdf.setLineWidth(w*mm)
    if fill:
        pdf.setFillColor(HexColor(fill))
        p.close()
    pdf.drawPath(p,stroke=1,fill=int(bool(fill)))
    pts=' '.join(f'{x:.3f},{y:.3f}' for x,y in points)
    svg.append(f'<polyline points="{pts}" stroke="{c}" stroke-width="{w}" fill="{fill or "none"}"/>')

def line(x,y,u,v,c=ink,w=.3): path([(x,y),(u,v)],c,w)
def box(x,y,a,b,fill=None,c=ink,w=.35):
    path([(x,y),(x+a,y),(x+a,y+b),(x,y+b),(x,y)],c,w,fill)
def text(x,y,s,h=3.3,c=ink,b=False,mid=False,rot=False):
    s=str(s)
    font='Helvetica-Bold' if b else 'Helvetica'
    pdf.saveState()
    pdf.translate(x*mm,(297-y)*mm)
    if rot: pdf.rotate(90)
    pdf.setFont(font,h*mm)
    pdf.setFillColor(HexColor(c))
    (pdf.drawCentredString if mid else pdf.drawString)(0,0,s)
    pdf.restoreState()
    svg.append(f'<text transform="translate({x} {y}) rotate({-90 if rot else 0})" font-size="{h}" font-weight="{700 if b else 400}" text-anchor="{"middle" if mid else "start"}" fill="{c}">{escape(s)}</text>')
def arc(x,y,r,a=0,b=360):
    return [(x+r*cos(t*pi/180),y+r*sin(t*pi/180)) for t in
            (a+(b-a)*i/48 for i in range(49))]
def hole(x,y,d,cs=False,k=1):
    path(arc(x,y,k*d/2),ink,.28,'#ffffff')
    if cs: path(arc(x,y,k*2.9),ink,.25)
    r=k*d/2+1.6
    line(x-r,y,x+r,y,dim,.15)
    line(x,y-r,x,y+r,dim,.15)
def measure(a,b,edge,at,label,vertical=False):
    def xy(x,y): return (y,x) if vertical else (x,y)
    e=1 if at>edge else -1
    for x,s in ((a,1),(b,-1)):
        path([xy(x,edge+e),xy(x,at+e*1.6)],dim,.18)
        path([xy(x,at),xy(x+s*2.2,at-.46),xy(x+s*2.2,at+.46)],dim,.12,dim)
    path([xy(a,at),xy(b,at)],dim,.21)
    text(*xy((a+b)/2,at-1.2),label,3.5,dim,True,True,vertical)
def vert(*args): measure(*args,vertical=True)
def block(x,y,width,title,*rows):
    box(x,y,width,8,pale,pale)
    text(x+2,y+5.6,title,3.25,dim,True)
    for i,s in enumerate(rows): text(x+2,y+14+i*6,s,3.15)
def sheet(n,title,scale,material):
    svg.clear()
    svg.append('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="Arial,Helvetica,sans-serif"><rect width="420" height="297" fill="white"/>')
    box(8,8,404,281)
    line(8,263,412,263)
    line(8,274,412,274,faint)
    text(13,270.5,'NIM  1W     /     '+title,5.1,ink,True)
    text(187,270.5,material,3.8,ink,True)
    text(311,270.5,'R1-E    /    NIM-0'+str(n)+'    /    '+str(n+1)+' OF 6',4,dim,True)
    text(13,281,'DFM REVIEW ONLY    /    NOT RELEASED FOR PRODUCTION',3.55,red,True)
    text(13,286,'Nominal geometry. Tolerances subject to supplier and fit review. Do not scale.',3)
    text(187,281,'A3   /   mm   /   '+scale+'   /   THIRD ANGLE',3.5,ink,True)
    text(187,286,'Y = 0 front face    /    +Y rear    /    +Z up    /    +X cover',3)
    text(311,281,'R1-E    /    2026-12-31    /    CAD 11b135e',3.35,ink,True)
    text(311,286,'A5052-H32    /    Formed dimensions',3)
def finish(name):
    pdf.showPage()
    file=out/(name+'.svg')
    file.write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf8',newline='\n')
    ElementTree.parse(file)

def cover(x,y,k=1):
    box(x,y,237.7*k,193*k)
    for u in (23,120,218):
        for v in (7.5,185.5): hole(x+u*k,y+v*k,3.3,True,k)
def front(x,y,k=1):
    box(x-17.1*k,y-110.65*k,34.2*k,221.3*k)
    for s in (-1,1):
        hole(x,y+s*105.25*k,6.53,False,k)
        for t in (-1,1): hole(x+t*7*k,y+s*72*k,3.3,True,k)
def window(x,y,k):
    a,h,r=10.005*k,25.72*k,1.65*k
    v=28.97*k
    path([(x-a,y-h),(x-r,y-h)]+arc(x,y-v,r,180,360)+
         [(x+r,y-h),(x+a,y-h),(x+a,y+h),(x+r,y+h)]+arc(x,y+v,r,0,180)+
         [(x-r,y+h),(x-a,y+h),(x-a,y-h)])
    for dx in (-5.945,5.945):
        for dy in (-28.97,28.97): hole(x+dx*k,y+dy*k,3.3,False,k)
def sink(x,y,t):
    block(x,y,102,'S   /   FLUSH SEAT    8:1','Ø3.3 THRU    /    Ø5.8 x 90° outside')
    a=x+51
    z=y+28
    for s in (-1,1):
        path([(a+s*36,z),(a+s*23.2,z),(a+s*13.2,z+10),(a+s*13.2,z+t*8),
              (a+s*36,z+t*8),(a+s*36,z)],ink,.36,pale)
    measure(a-23.2,a+23.2,z,z-7,'Ø5.8')
    measure(a-13.2,a+13.2,z+t*8,z+t*8+9,'Ø3.3')
    text(x+2,z+t*8+17,f'Depth 1.25   /   residual {t-1.25:g}   /   verify head',3.15)

def profile(x,y,k):
    # XZ section through the uniform frame, excluding vent and screw rows.
    def half(s):
        z=96.8*s
        return ([(14.2,83*s)]+arc(11.2,z,3,0,90*s)+arc(-12.7,z,3,90*s,180*s))
    outer=half(1)+half(-1)[::-1]
    def inner(s):
        z=96.8*s
        return ([(12.7,83*s)]+arc(11.2,z,1.5,0,90*s)+arc(-12.7,z,1.5,90*s,180*s))
    pts=outer+inner(-1)+inner(1)[::-1]+outer[:1]
    path([(x+k*u,y-k*v) for u,v in pts],ink,.24,pale)

def vents(x,y,k):
    for a in (-7.25,-.75,5.75):
        for b in [21.6+25.5*i for i in range(9)]:
            u,v=x+b*k,y+a*k
            path(arc(u+8.5*k,v,2*k,-90,90)+arc(u-8.5*k,v,2*k,90,270)+
                 [(u+8.5*k,v-2*k)],ink,.24)

sheet(0,'GENERAL ASSEMBLY','1:2','6 SHEET PARTS    /    533.0 g NOM.')
front(42,150,.5)
# Side and plan share the same Y datum.
x=85
box(x,150-55.325,1.5,110.65)
box(x+122.1,100.2,.75,99.6)
box(x+1.5,100.1,119.1,99.8)
cover(x+1.5,101.75,.5)
# End tabs close the small gaps at the panel interfaces.

box(x+120.6,110,1.5,50,pale)

box(x+120.6,45.65,1.5,12.35,pale)
measure(x,x+122.85,205.325,217,'245.7')
vert(94.675,205.325,33.45,20,'221.3')
measure(33.45,50.55,94.675,83,'34.2')
box(x,43.45,1.5,17.1)
box(x+122.1,44.25,.75,15.5)
box(x+1.5,44.15,119.1,14.95)
box(x+1.5,59.1,118.85,.75)
vents(x,52,.5)
vert(44.15,59.85,205.6,220,'31.4')
vert(100.1,199.9,205.6,220,'199.6')
for u,v,t in [(24,228,'FRONT'),(85,228,'RIGHT   /   SIDE ACCESS'),(85,34,'TOP   /   27 VENTS')]:
    text(u,v,t,3.6,dim,True)
for u,v,t in [(85.7,95,'03'),(145,102,'02'),(207.5,102,'04'),(145,44.15,'01')]:
    line(u,v,u,v-12,dim)
    text(u,v-14,t,3.5,dim,True,True)
text(18,21,'00    /    ENVELOPE AND SERVICE ACCESS',4.2,dim,True)
block(243,15,161,'ITEM    /    PER MODULE',
      '01     Main frame        1.5     5 bends, 10 nut pilots, 2 angle screws',
      '02     Side cover         1.5     6 flush screws',
      '03     Front panel        3.0     4 flush screws, 2 bin holes',
      '04     Rear panel         1.5     4 flush screws, connector window',
      '05     Two bent angles. Total 16 screws and 16 nuts. See sheet 6.')
block(243,62,161,'A   /   UPPER SEAT    4:1    /    X-Z AT Y = 123',
      'Lower edge mirrored at Z = 0. Fastener and holes omitted.')
# Upper right bend, local section
u,v=284,93
def local(points): return [(u+4*(a-11.2),v+4*(96.8-b)) for a,b in points]
path(local([(0,99.8)]+arc(11.2,96.8,3,90,0)+[(14.2,83),(12.7,83)]
           +arc(11.2,96.8,1.5,0,90)+[(0,98.3),(0,99.8)]),ink,.35,pale)
box(296,94.2,6,68,'#c5e4e6')
vert(94.2,148.2,302,315,'13.5 seat')
line(269,124.2,308,124.2,dim,.24)
line(319,124.2,329,124.2,dim,.24)
text(332,125.4,'M3 axis   Z +89',3.4)
text(332,95,'02   /   Z +96.5',3.4)
text(332,149,'01   /   Z +83',3.4)
text(244,109,'01   Ri 1.5',3.5)
text(332,161,'+X outward',3.4,dim,True)
block(243,174,161,'ASSEMBLY   /   HOLD POINTS',
      'Clamp 01 and 02 against 03 at Y 3. Fit angles per sheet 6.',
      'Keep heads flush. Check nut clearance and thread engagement.',
      'Verify connector, hood, grounding and bin interface on hardware.',
      'Confirm tool access, edge distances and bend sequence.',
      'Proposed review limits only, mm',
      'Cut ±0.1    /    Bend position ±0.3    /    Angle ±1°',
      'Confirm hole registration and coplanarity separately.',
      'No tolerance stack or fit approval implied.')
block(16,237,211,'SCOPE    /    NOMINAL SHEET METAL',
      'Angles and hardware omitted. No nominal gap at front. Verify actual seating.')
finish('00_assembly')

sheet(1,'MAIN FRAME','1:1','01    /    t 1.5    /    QTY 1')
# Right view from the cover side. PCB countersinks face away.
x=24
y=154
box(x+3,y-99.8,238.2,199.6)
for z in (54.2,237):
    box(x+3,z,238.2,16.8,pale)
for z in (57.2,250.8): line(x+3,z,x+241.2,z,faint,.22)
for u,a,b in [(241.2,74,174)]:
    box(x+u,a,3,b-a)
for u in (26,123,221):
    for v in (-89,89): hole(x+u,y-v,4.25)
for u in (30,210):
    for v in (-65,65): hole(x+u,y-v,3.3)
box(x+3,17,238.2,29.9)
vents(x,32.7,1)
for z in (-72,72): hole(x+13,y-z,3.3)
for pos in (x+241.2,): box(pos,20,3,24.7)
for z in (20,43.9): line(x+3,z,x+241.2,z,faint,.22)
vert(54.2,253.8,30,17,'199.6')
measure(x+3,x+244.2,74,97,'241.2  TO REAR TAB')
text(38,15,'TOP    /    MATCHING VENTS BELOW',3.3,dim,True)
text(38,106,'RIGHT    /    COVER REMOVED',4,dim,True)
block(38,115,108,'A    /    4 PCB HOLES',
      'Y 30, 210    /    Z ±65',
      'Ø3.3 THRU, Ø5.8 x 90° on -X face',
      'Confirm spacer and board pattern.')
block(154,115,98,'B    /    6 SIDE NUT PILOTS',
      'Y 26, 123, 221    /    Z ±89',
      'Ø4.25 THRU, M3 clinch provisional',
      'Seat X +14.2, return edge Z ±83')
block(38,167,214,'C    /    27 SLOTS PER FACE    /    54 TOTAL',
      '21 long along Y x 4 wide, ends R2. X -7.25, -0.75, +5.75.',
      'Y 21.6 to 225.6 in 25.5 steps. Minimum web 2.5. Check 3.45 margin to bend tangent.',
      'Web and returns extend from Y 3 to 241.2. Outside left face X -15.7.')
text(38,210,'ALL LOCATIONS IN ASSEMBLY XYZ    /    Y = 0 AT FRONT PANEL OUTSIDE',3.2,dim,True)
profile(295,154,1)
measure(279.3,309.2,54.2,43,'29.9')
text(279,30,'X-Z  /  Y 34',3.4,dim,True)
block(317,16,89,'D    /    REAR TAB',
      '4 x Ø4.25 THRU, X ±7',
      'Front edge flat, no tabs',
      'Rear Y 244.2, Z 0 and +72',
      'Tab limits X -12.7 to +12',
      'Front joint per sheet 6',
      'Rear Z -20 to +80')
text(358,77,'REAR   1:2',3.05,dim,True,True)
box(351.65,84,12.35,50)
for z in (8,80):
    for side in (-1,1): hole(358+side*3.5,84+z/2,4.25,False,.5)
text(320,148,'FRONT EDGE Y 3',3.2,dim,True)
text(320,155,'2 x Ø3.3, Ø5.8 x 90° on -X',3.1)
text(320,162,'Y 13, Z ±72',3.1)
block(317,173,89,'5 SEGMENTS    /    90°',
      'Ri 1.5, Ro 3.0 throughout',
      '4 parallel to Y at X -12.7, +11.2',
      'Z ±96.8, returns toward Z 0',
      '1 parallel to Z at X -12.7',
      'Y 241.2, turn toward +X',
      'Develop to supplier tooling.',
      'Verify reliefs, grain and springback.',
      'Check tooling before nut insertion.',
      'Deburr. Finish per RFQ.',
      'Proposed cut ±0.1, bend ±0.3.',
      'See sheet 1 for review limits.')
finish('01_frame')

sheet(2,'SIDE COVER','1:1','02    /    t 1.5    /    QTY 1')
x,y=34,46
cover(x,y)
measure(x,x+237.7,y,20,'237.7')
for a,b,t in [(0,23,'23'),(23,120,'97'),(120,218,'98'),(218,237.7,'19.7')]:
    measure(x+a,x+b,y+7.5,34,t)
vert(y,y+193,x,19,'193')
vert(y+7.5,y+185.5,x+218,279,'178')
text(151,141,'OUTSIDE    /    +X FACE',4,dim,True,True)
text(151,150,'FRONT     <     Y     >     REAR',3.3,dim,False,True)
text(34,251,'Z = 0 AT MID-HEIGHT    /    EDGE TO HOLE ROW 7.5 EACH END',3.5,dim,True)
block(297,17,102,'6 x S   /   OUTSIDE',
      'Y 26, 123, 221    /    Z ±89',
      'Y limits 3 to 240.7',
      'Z limits -96.5 to +96.5',
      'X limits +14.2 to +15.7',
      'Flat blank, no bends')
sink(297,73,1.5)
block(297,162,102,'INTERFACE    /    01',
      'Match all six frame nut pilots.',
      'Seat front edge on 03 at Y 3. Check fit.',
      'Check flatness after countersinking.',
      'Do not force misaligned fasteners.',
      'Deburr. Finish per RFQ.',
      'Cut ±0.1 proposed, see sheet 1.',
      'Confirm actual hole position tolerance.',
      'Keep heads within X +15.7.')
finish('02_cover')

sheet(3,'FRONT PANEL','1:1','03    /    t 3.0    /    QTY 1')
front(75,144)
measure(57.9,92.1,33.35,21,'34.2')
vert(33.35,254.65,57.9,22,'221.3')
vert(38.75,249.25,75,38,'210.5')
vert(72,216,82,110,'144')
measure(68,82,72,59,'14')
box(137,33.35,3,221.3,pale)
text(128,25,'t 3.0',3.6,dim,True)
block(165,18,109,'FRONT   /   VIEW FROM -Y',
      'X ±17.1    /    Z ±110.65',
      'Y 0 to 3. Face at Y 0.',
      'Z = 0 at panel mid-height.',
      'X = 0 on vertical centreline.')
block(165,68,109,'4 x S   /   PANEL MOUNT',
      'X ±7    /    Z ±72',
      'Countersink on front face.',
      'Confirm M3 length for 3 mm panel.')
block(165,114,109,'2 x Ø6.53 THRU   /   BIN',
      'X 0    /    Z ±105.25',
      'Hole centres 5.4 from ends.',
      'No backside seat modelled.',
      'Check retaining screw and bin pitch.')
sink(294,18,3)
block(294,114,102,'HOLD    /    BIN INTERFACE',
      'Confirm 6-32 UNC hardware.',
      'Verify rear seat before machining.',
      'See joint F on sheet 6.',
      'FLAT PANEL. DO NOT BEND.')
block(165,177,231,'DETAIL    /    TOP END    2:1',
      'Upper bin hole is symmetric about X = 0. Bottom end mirrored.')
path([(194,244),(194,204),(262.4,204),(262.4,244)])
hole(228.2,214.8,6.53,False,2)
vert(204,214.8,228.2,277,'5.4')
text(300,210,'Ø6.53 THRU',4,dim,True)
text(300,221,'Deburr. Finish per RFQ.',3.25)
text(300,229,'Cut ±0.1 proposed, see sheet 1.',3.25)
finish('03_front')

sheet(4,'REAR PANEL','1:1','04    /    t 1.5    /    QTY 1')
box(39.5,41.4,31,199.2)
for u in (-7,7):
    for z in (0,72): hole(55+u,141-z,3.3,True)
window(55,201.5,1)
measure(39.5,70.5,41.4,26,'31')
vert(41.4,240.6,39.5,21,'199.2')
vert(69,141,62,85,'72')
vert(141,201.5,70.5,85,'60.5')
text(39,251,'REAR   /   +Y FACE',3.4,dim,True)
text(115,22,'DETAIL W    /    CONNECTOR    3:1',4,dim,True)
window(183,137,3)
measure(152.985,213.015,59.84,32,'20.01')
vert(59.84,214.16,152.985,118,'51.44')
vert(50.09,223.91,200.835,244,'57.94')
measure(165.165,200.835,223.91,242,'11.89')
line(139,137,227,137,dim,.18)
line(183,66,183,140,dim,.18)
line(183,150,183,208,dim,.18)
text(183,147,'W  /  Z -60.5',3.4,dim,True,True)
block(269,17,136,'4 x S    /    PANEL MOUNT',
      'X ±7    /    Z 0 and +72. Outside Y 245.7.',
      'X ±15.5    /    Z ±99.6    /    Y 244.2 to 245.7',
      'Z = 0 at panel mid-height. +X left in rear view.')
sink(269,56,1.5)
block(269,137,136,'W    /    PROVISIONAL OPENING',
      'Centre X 0, Z -60.5. Rectangular 20.01 x 51.44.',
      '4 x Ø3.3 THRU at X ±5.945, Z -60.5 ±28.97.',
      '2 guide slots, width 3.3, centred on X 0.',
      'End radii 1.65 centred at Z -60.5 ±28.97.',
      'Straight extension 3.25 from each window edge.',
      'Window corners sharp in CAD. Confirm cut radius.')
block(269,198,136,'HOLD    /    VERIFY BEFORE CUTTING',
      'Confirm housing, guide and hood against real parts.',
      'Check mating depth and lower panel deflection.',
      'Verify connector position on bin. Deburr all edges.',
      'Finish per RFQ. Proposed cut ±0.1, see sheet 1.',
      'Connector tolerances require separate confirmation.')
finish('04_rear')
sheet(5,'FLAT FRONT AND ANGLE','AS SHOWN','05    /    QTY 2    /    t 1.5')
text(17,21,'F   /   TOP SECTION AT Z +72    5:1',4,dim,True)
box(34,41.5,15,171,pale)
box(49,48.5,101,7.5,'#accfd8')
box(49,198,101,7.5,'#accfd8')
gold='#f4ce8b'
path([(49,187)]+arc(64,71,15,180,270)+[(129,56),(129,63.5)]+
     arc(64,71,7.5,270,180)+[(56.5,187),(49,187)],ink,.32,gold)
# Schematic section through both directions of fastening.
for v in (92,162):
    box(56.5,v-16,15,32,'#d5e4df')
    path([(34,v-14.5),(41,v-7.5),(74,v-7.5),(74,v+7.5),(41,v+7.5),
          (34,v+14.5),(34,v-14.5)],ink,.28,'#bbcbd3')
box(83,63.5,32,15,'#d5e4df')
path([(84.5,48.5),(91.5,55.5),(91.5,78.5),(106.5,78.5),(106.5,55.5),
      (113.5,48.5),(84.5,48.5)],ink,.28,'#bbcbd3')
text(39,35,'03   FLAT',3.5,dim,True)
text(111,44,'01   FRAME',3.4,dim,True)
text(109,213,'02   COVER',3.4,dim,True)
text(20,127,'FRONT    /    Y = 0',3.4,dim,True,True,True)
line(53,127,73,127,dim)
text(76,128,'05   BENT ANGLE',3.5,ink,True)
text(79,94,'M3 x 8',3.4,ink,True)
text(96,33,'M3 x 6',3.4,ink,True,True)
line(99,35,99,48,dim)
line(49,198,59,190,red,.45)
line(59,190,151,190,red,.45)
text(90,187,'0 NOM. AT Y 3',3.5,red,True)
measure(34,49,212.5,225,'3')
text(17,241,'03 is flat. Bend only the separate angles at this joint.',3.15)
text(17,249,'Keep overhang 1.4 per side and 10.85 top and bottom.',3.15)
text(177,21,'05   /   FORMED VIEWS    4:1',4,dim,True)
box(186,43,104.8,64)
line(198,43,198,107,faint)
box(321,43,64,64)
line(373,43,373,107,faint)
for a in (214.8,270.8): hole(a,75,4.25,False,4)
hole(345,75,4.25,False,4)
measure(186,290.8,43,33,'26.2')
measure(321,385,43,33,'16')
vert(43,107,290.8,303,'16')
measure(186,214.8,75,117,'7.2')
measure(214.8,270.8,75,117,'14')
measure(345,385,75,117,'10')
text(199,128,'FRONT   /   +X RIGHT',3.1,dim,True)
text(323,128,'LEFT   /   +Y LEFT',3.1,dim,True)
block(176,141,224,'05   /   TWO IDENTICAL ANGLES    /    3 x Ø4.25 PILOTS PER ANGLE',
      'A5052-H32 t 1.5. Bend once 90°, Ri 1.5, Ro 3.0. Bend axis X -11.2, Y 6.',
      'Place at Z ±72. All holes at mid-height. Front X ±7, side Y 13.',
      'Front face Y 3. Left face X -14.2. Fit M3 nuts on inside of both legs.',
      'Confirm nut tooling, hole diameter, bend clearance and grain before cutting.',
      'Heads and nuts are schematic. Match actual hardware to countersinks.')
block(176,198,224,'FIT REVIEW    /    ZERO NOMINAL FRONT GAP',
      '4 front M3 x 8, 2 left M3 x 6. Keep 128 clear between angles.',
      'Seat frame and cover against 03 before tightening. Use a fixture to align holes.',
      'Check bracket rotation and deflection, gap after finishing and cover removal.',
      'Control space X ±10, Z ±60, Y 3 to 17. Assumed PCB begins at Y 18.',
      'Actual component depths, wiring and thermal clearances require review.')
finish('05_front_joint')
pdf.save()
pages=PdfReader(out/'NIM_R1E_A3.pdf').pages
if len(pages)!=6: raise ValueError('page count')
for i,page in enumerate(pages):
    if (abs(float(page.mediabox.width)/mm-420)>.01 or
        abs(float(page.mediabox.height)/mm-297)>.01 or
        f'NIM-0{i}' not in page.extract_text()):
        raise ValueError(f'Invalid A3 page {i}')
print('PASS drawings: 6 A3 sheets, 6 SVG')
