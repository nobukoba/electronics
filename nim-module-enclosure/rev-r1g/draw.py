"""A3 review drawings for the frozen R1-G model. Coordinates in paper mm."""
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
    'build.py':'f5e320eafde9d74a1fc91a39c25082d0ab814553',
    '01_frame.step':'0f00a9ca1874d553429f44090489bc16862af075',
    '02_cover.step':'d49e0d1bcdb7a08c5346422365614f8c4b69895b',
    '03_front.step':'b18f372b107c89449edd9eb6a1b698f4c382a852',
    '04_rear.step':'3b7f03db189693e8c04246b5ec18e8ffd1f60193',
    'R1G.step':'e8dc65d37136a002946df1b0298850a36ac91b1e',
    'R1G_fit.step':'75a16718fb59cd801d5c3f34eff18178e4a96b46',
}.items():
    raw = (root/name).read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()!=ref:
        raise ValueError(f'Review drawing dimensions against changed {name}')

pdf = Canvas(str(out/'NIM_R1G_A3.pdf'), pagesize=(420*mm,297*mm), invariant=1)
pdf.setTitle('NIM 1W  /  R1-G  /  Sheet metal review')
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
    text(311,270.5,'R1-G    /    NIM-0'+str(n)+'    /    '+str(n+1)+' OF 6',4,dim,True)
    text(13,281,'DFM REVIEW ONLY    /    NOT RELEASED FOR PRODUCTION',3.55,red,True)
    text(13,286,'Nominal geometry. Tolerances subject to supplier and fit review. Do not scale.',3)
    text(187,281,'A3   /   mm   /   '+scale+'   /   THIRD ANGLE',3.5,ink,True)
    text(187,286,'Y = 0 front face    /    +Y rear    /    +Z up    /    +X cover',3)
    text(311,281,'R1-G    /    2026-12-31    /    CAD f5e320e',3.35,ink,True)
    text(311,286,'A5052-H32    /    Formed dimensions',3)
def finish(name):
    pdf.showPage()
    file=out/(name+'.svg')
    file.write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf8',newline='\n')
    ElementTree.parse(file)

def cover(x,y,k=1):
    box(x,y,241.2*k,193*k)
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
        z=97.05*s
        return ([(14.2,83*s)]+arc(11.45,z,2.75,0,90*s)+arc(-12.95,z,2.75,90*s,180*s))
    outer=half(1)+half(-1)[::-1]
    def inner(s):
        z=97.05*s
        return ([(12.7,83*s)]+arc(11.45,z,1.25,0,90*s)+arc(-12.95,z,1.25,90*s,180*s))
    pts=outer+inner(-1)+inner(1)[::-1]+outer[:1]
    path([(x+k*u,y-k*v) for u,v in pts],ink,.24,pale)

def vents(x,y,k):
    for a in (-7.25,-.75,5.75):
        for b in [21.6+25.5*i for i in range(9)]:
            u,v=x+b*k,y+a*k
            path(arc(u+8.5*k,v,2*k,-90,90)+arc(u-8.5*k,v,2*k,90,270)+
                 [(u+8.5*k,v-2*k)],ink,.24)

sheet(0,'GENERAL ASSEMBLY','1:2','4 SHEET PARTS    /    529.2 g NOM.')
front(42,150,.5)
# Side and plan share the same Y datum.
x=85
box(x,150-55.325,1.5,110.65)
box(x+122.1,100.2,.75,99.6)
box(x+1.5,100.1,120.6,99.8)
cover(x+1.5,101.75,.5)
# End tabs close the small gaps at the panel interfaces.




measure(x,x+122.85,205.325,217,'245.7')
vert(94.675,205.325,33.45,20,'221.3')
measure(33.45,50.55,94.675,83,'34.2')
box(x,43.45,1.5,17.1)
box(x+122.1,44.25,.75,15.5)
box(x+1.5,44.15,120.6,14.95)
box(x+1.5,59.1,120.6,.75)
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
      '01     Main frame        1.5     8 bent segments, 14 nut pilots',
      '02     Side cover         1.5     6 flush screws',
      '03     Front panel        3.0     4 flush screws, 2 bin holes',
      '04     Rear panel         1.5     4 flush screws, connector window',
      'M3     14 screws and 14 nuts. Integral tabs per sheet 6.')
block(243,62,161,'A   /   UPPER SEAT    4:1    /    X-Z AT Y = 123',
      'Lower edge mirrored at Z = 0. Fastener and holes omitted.')
# Upper right bend, local section
u,v=285,92
def local(points): return [(u+4*(a-11.45),v+4*(97.05-b)) for a,b in points]
path(local([(0,99.8)]+arc(11.45,97.05,2.75,90,0)+[(14.2,83),(12.7,83)]
           +arc(11.45,97.05,1.25,0,90)+[(0,98.3),(0,99.8)]),ink,.35,pale)
box(296,94.2,6,68,'#c5e4e6')
vert(94.2,148.2,302,315,'13.5 seat')
line(269,124.2,308,124.2,dim,.24)
line(319,124.2,329,124.2,dim,.24)
text(332,125.4,'M3 axis   Z +89',3.4)
text(332,95,'02   /   Z +96.5',3.4)
text(332,149,'01   /   Z +83',3.4)
text(244,109,'01   Ri 1.25',3.5)
text(332,161,'+X outward',3.4,dim,True)
block(243,174,161,'ASSEMBLY   /   HOLD POINTS',
      'Seat 01 and 02 against both panels. See sheet 6.',
      'Keep heads flush. Check nut clearance and thread engagement.',
      'Verify connector, hood, grounding and bin interface on hardware.',
      'Confirm tool access, edge distances and bend sequence.',
      'Proposed review limits only, mm',
      'Cut ±0.1    /    Bend position ±0.3    /    Angle ±1°',
      'Confirm hole registration and coplanarity separately.',
      'No tolerance stack or fit approval implied.')
block(16,237,211,'SCOPE    /    NOMINAL SHEET METAL',
      'Hardware omitted. Straight edges seat on both panels. Local reliefs at tabs.')
finish('00_assembly')

sheet(1,'MAIN FRAME','1:1','01    /    t 1.5    /    QTY 1')
# Right view from the cover side. PCB countersinks face away.
x=24
y=154
box(x+3,y-99.8,241.2,199.6)
for z in (54.2,237):
    box(x+3,z,241.2,16.8,pale)
for z in (56.95,251.05): line(x+3,z,x+244.2,z,faint,.22)
for u,rows,sign in [(x+3,(-72,72),1),(x+244.2,(0,72),-1)]:
    for z in rows:
        box(min(u,u+2.75*sign),y-z-8,2.75,16,'#f4ce8b')
        for side in (-1,1):
            box(min(u,u+6.5*sign),y-z+side*9.5-1.5,6.5,3,'#ffffff',ink,.18)
for u in (26,123,221):
    for v in (-89,89): hole(x+u,y-v,4.25)
for u in (30,210):
    for v in (-65,65): hole(x+u,y-v,3.3)
box(x+3,17,241.2,29.9)
vents(x,32.7,1)


for z in (19.75,44.15): line(x+3,z,x+244.2,z,faint,.22)
vert(54.2,253.8,30,17,'199.6')
measure(x+3,x+244.2,74,97,'241.2  OVERALL')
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
      'Y 21.6 to 225.6 in 25.5 steps. Minimum web 2.5. Check 3.70 margin to bend tangent.',
      'Web and returns extend from Y 3 to 244.2. Outside left face X -15.7.')
text(38,210,'ALL LOCATIONS IN ASSEMBLY XYZ    /    Y = 0 AT FRONT PANEL OUTSIDE',3.2,dim,True)
profile(295,154,1)
measure(279.3,309.2,54.2,43,'29.9')
text(279,30,'X-Z  /  Y 34',3.4,dim,True)
block(317,16,89,'D    /    INTEGRAL TABS',
      '8 x Ø4.25 THRU, X ±7',
      'Front Y 3, Z ±72',
      'Rear Y 244.2, Z 0 and +72',
      'Flat X -12.95 to +12',
      'Each tab 16 high, holes centred.',
      'See sheet 6 for reliefs.')
for a,rows,label in [(338,(-72,72),'FRONT'),(383,(0,72),'REAR')]:
    text(a,77,label+'  1:2',3.05,dim,True,True)
    for z in rows:
        v=121-z/2
        box(a-6.475,v-4,12.475,8,pale)
        for side in (-1,1): hole(a+side*3.5,v,4.25,False,.5)
block(317,173,89,'8 SEGMENTS    /    90°',
      'Ri 1.25, Ro 2.75 throughout',
      '4 parallel to Y at X -12.95, +11.45',
      'Z ±97.05, returns toward Z 0',
      '4 parallel to Z at X -12.95',
      'Y 5.75 and 241.45, turn toward +X',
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
measure(x,x+241.2,y,20,'241.2')
for a,b,t in [(0,23,'23'),(23,120,'97'),(120,218,'98'),(218,241.2,'23.2')]:
    measure(x+a,x+b,y+7.5,34,t)
vert(y,y+193,x,19,'193')
vert(y+7.5,y+185.5,x+218,279,'178')
text(151,141,'OUTSIDE    /    +X FACE',4,dim,True,True)
text(151,150,'FRONT     <     Y     >     REAR',3.3,dim,False,True)
text(34,251,'Z = 0 AT MID-HEIGHT    /    EDGE TO HOLE ROW 7.5 EACH END',3.5,dim,True)
block(297,17,102,'6 x S   /   OUTSIDE',
      'Y 26, 123, 221    /    Z ±89',
      'Y limits 3 to 244.2',
      'Z limits -96.5 to +96.5',
      'X limits +14.2 to +15.7',
      'Flat blank, no bends')
sink(297,73,1.5)
block(297,162,102,'INTERFACE    /    01',
      'Match all six frame nut pilots.',
      'Match length after finish. No preload.',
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
sheet(5,'INTEGRAL END TABS','AS SHOWN','01    /    4 TABS    /    t 1.5')
# Both sections look down on the same row of fasteners.
for front_end,origin,way in [(True,38,1),(False,253,-1)]:
    def uv(d,x):
        return (origin+way*d*5,124+5*x)
    def shape(points,colour):
        path([uv(d,x) for d,x in points+points[:1]],ink,.32,colour)
    t=3 if front_end else 1.5
    half=17.1 if front_end else 15.5
    shape([(-t,-half),(0,-half),(0,half),(-t,half)],pale)
    # Outer and inner quarter circles; X is down in these top views.
    shape([(17,-15.7)]+arc(2.75,-12.95,2.75,270,180)+[(0,12),(1.5,12)]
          +arc(2.75,-12.95,1.25,180,270)+[(17,-14.2)],'#f4ce8b')
    shape([(0,14.2),(17,14.2),(17,15.7),(0,15.7)],'#accfd8')
    for x in (-7,7):
        shape([(1.5,x-3.2),(4.5,x-3.2),(4.5,x+3.2),(1.5,x+3.2)],'#d5e4df')
        tip=5 if front_end else 4.5
        shape([(-t,x-2.9),(1.4-t,x-1.5),(tip,x-1.5),(tip,x+1.5),
               (1.4-t,x+1.5),(-t,x+2.9)],'#bbcbd3')
    x=origin+way*51
    text(x,19,'F   /   FRONT    5:1' if front_end else 'R   /   REAR    5:1',4,dim,True,True)
    path([uv(.4,-15.2),uv(4,-18.4),uv(10,-18.4)],red,.38)
    text(origin+way*13*5,33,'R2.75',3.5,red,True,True)
    text(x,91,'M3 x 8' if front_end else 'M3 x 6',3.3,ink,True,True)
    text(x,125,'01   /   TAB',3.4,ink,True,True)
    text(x,212,'02   /   COVER',3.2,dim,True,True)
    path([uv(0,14.2),uv(3,11),uv(13,11)],dim,.3)
    text(x,176,'0 NOM.',3.2,dim,True,True)
block(16,221,250,'TOP SECTIONS AT Z +72    /    BOTH PANELS FLAT',
      '03 front inside Y 3. 04 rear inside Y 244.2. End-to-end opening 241.2.',
      'Panel and cover edges meet on straight runs. Local left-wall recess at each bend.',
      'Nominal fit only. Match cover to finished opening. No preload. Hardware simplified.')
text(278,19,'01   /   LEFT WALL RELIEF    5:1',3.8,dim,True)
# Detail viewed from the exterior of the left side, front on the right.
a=380
box(297,36,83,130,pale)
for y in (53.5,148.5):
    path([(a,y-7.5)]+arc(a-25,y,7.5,270,90)+[(a,y+7.5)],ink,.3,'#ffffff')
box(a-13.75,61,13.75,80,'#f4ce8b')
line(a-13.75,61,a-13.75,141,ink,.4)
vert(61,141,a,395,'16')
measure(a-32.5,a,53.5,29,'6.5')
text(327,96,'WEB',3.6,ink,True,True)
text(327,104,'-Y RIGHT',3,dim,True,True)
text(373,101,'R2.75 BEND',3.1,ink,True,True,True)
text(300,48,'3 WIDE   /   R1.5 TIP',3.1,dim,True)
block(278,176,126,'8 RELIEFS   /   2 PER TAB',
      'Front shown. Mirror in Y for rear.',
      'Tab centres at Z ±72 front, 0 and +72 rear.',
      'Depth 6.5 from the panel seating plane.',
      'End radius centre 5.0 from that plane.',
      'Keep straight web ends at the seating plane.',
      'Inside R1.25, outside R2.75. Bend toward +X.',
      'Verify tooling, bend ends and reliefs.',
      'No separate brackets or side fixing screws',
      'for the end tabs. Do not bend either panel.')
finish('05_end_joints')
pdf.save()
pages=PdfReader(out/'NIM_R1G_A3.pdf').pages
if len(pages)!=6: raise ValueError('page count')
for i,page in enumerate(pages):
    if (abs(float(page.mediabox.width)/mm-420)>.01 or
        abs(float(page.mediabox.height)/mm-297)>.01 or
        f'NIM-0{i}' not in page.extract_text()):
        raise ValueError(f'Invalid A3 page {i}')
print('PASS drawings: 6 A3 sheets, 6 SVG')
