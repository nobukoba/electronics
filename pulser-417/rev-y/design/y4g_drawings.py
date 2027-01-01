"""A4 landscape review set. Run in rev-y with Meiryo, reportlab, pypdf and Pillow."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4,landscape
from pypdf import PdfReader,PdfWriter
from io import BytesIO
import csv
g=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
b=g/'bottom-only'
a=b/'case/slim'
out=b/'final'
out.mkdir(exist_ok=True)
for k,n in [('J','meiryo'),('B','meiryob')]:
    pdfmetrics.registerFont(TTFont(k,'C:/Windows/Fonts/'+n+'.ttc'))
W,H=landscape(A4)
buf=BytesIO()
c=Canvas(buf,pagesize=(W,H),invariant=1)
ink='#17324a'
teal='#006e70'
rust='#a13d21'
def box(x,y,w,h,fill='#eef4f6'):
    c.setFillColor(color(fill))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def label(x,y,s,sz=11,fg=ink,font='J'):
    c.setFillColor(color(fg))
    c.setFont(font,sz)
    assert x+pdfmetrics.stringWidth(s,font,sz)<W-19,(s,x)
    c.drawString(x,H-y,s)
def pic(path,x,y,w,h):
    c.drawImage(str(path),x,H-y-h,width=w,height=h,preserveAspectRatio=True,mask='auto')
def header(title,n):
    label(32,31,'PP417    /    Y4G      +      SMA     /     0.20 mm',10,teal,'B')
    label(32,66,title,21,ink,'B')
    label(640,35,'試作審査用    /    製造保留',12,rust,'B')
    box(32,81,778,1,teal)
    box(32,554,778,1,teal)
    label(32,574,'A4 横     /     単位 mm     /     図は縮尺なし     /     加工には Gerber・STL を使用',9)
    label(757,574,f'{n:02d}   /   04',10,teal,'B')
def para(x,y,head,*lines):
    label(x,y,head,13,teal,'B')
    for j,s in enumerate(lines):
        label(x,y+23+18*j,s,10.5)
header('実装面と手はんだの分担',2)
for x,t,f in [(32,'表面   /   電池側・SMA は左・署名は左上','top'),(428,'裏面   /   JLC 実装・SMA は右','bottom')]:
    label(x,109,t,13,ink,'B')
    pic(g/(f+'.png'),x,120,382,250)
para(32,399,'手元で取り付ける部品   /   2 点','BT1   Keystone 3034TR。電池の＋面はホルダー側。','中央の負極接触面には、はんだを盛らない。','J1   BWSMA-KE-P001。長い中心ランドは表面。','外皮の脚は両面。電池を外し、ケースに仮合わせする。')
para(428,399,'JLC Economic 候補   /   裏面 34 点','31.15 × 25.50、2 層、板厚 1.60、1 oz、ENIG。','C9 と C14 は未実装。L2 は 27 Ω 抵抗、コイルは L1 のみ。','座標は表から見た左下原点。CPL を手で反転しない。','U5 の向き、SW1 の張り出し、捨て基板は工場確認。')
box(32,506,778,33)
label(44,527,'J1 の溝は公称 1.70。端部の仕上がり板厚を実測する。入らない場合は無理に押し込まない。',11,rust,'B')
c.showPage()
header('ケース　左 OFF・右 ON　線幅 0.85　深さ 0.80　間隔 4.15',3)
pic(a/'closed.png',32,102,360,275)
pic(a/'switch.png',418,102,390,275)
para(32,400,'外形 34.35 × 28.70 × 11.85   /   突起を除く','重なり 0.15、横隙間 0.30。M2×10 とナット各 4 個。','頭の沈み 1.03、ナット厚 1.60、座の樹脂厚 2.13。','公称のねじの重なりは 1.10。実物でかかりを確認する。','電池側の皿座は一部開放。締めすぎ・金具接触に注意。')
para(428,400,'開口 6.90 角   /   本体 6.50 角','公称の隙間は片側 0.20。上下は同じ版で揃える。','左右の縁は上下両方で確認し、干渉箇所を印す。','基板と金具を外し、干渉する樹脂だけを少しずつ削る。','削り粉を除き、仮合わせとナットの回転を再確認する。')
box(32,506,778,33)
label(44,527,'外周隙間 0.20。上蓋の下端と SMA 開口の当たる樹脂のみ 0.05 ずつ調整。段の上端・ねじ座・基板は削らない。',10.5,rust,'B')
c.showPage()
header('裏面テストポイントと測定順序',4)
pic(g/'probe-map.png',26,97,498,352)
probes=list(csv.DictReader((g/'probes.csv').open()))
for i,row in enumerate([['番号','信号','左から','上から','径']]+[list(z.values()) for z in probes]):
    y=103+i*24
    box(532,y,278,24,teal if not i else '#eef4f6' if i%2 else '#f9fbfc')
    for x,s in zip([539,585,653,713,770],row):
        label(x,y+16,s,9.7,'#ffffff' if not i else ink,'B' if not i else 'J')
label(532,436,'座標は裏面を正面に見た左上基準。CPL とは別。',9)
box(32,454,778,32,'#fbede6')
label(42,475,'接地式オシロの基準は J1 外皮・TP3・TP10（GND）。TP2 は VEE。GND と VEE を短絡させない。',10.7,rust,'B')
label(32,507,'① 電池なしで短絡確認。通電後は VIN−VEE、GND−VEE（安定時 2.5 V）、EN、CLK、DRV の順に確認。',10.6)
label(32,530,'② 出力は同軸で 50 Ω 終端。TP12 は低容量プローブで個別に測る。出力波高の判定時は内部プローブを外す。',10.6)
c.showPage()
c.save()
doc=PdfWriter()
for source in [g/'circuit.pdf',buf]:
    for page in PdfReader(source).pages:
        assert page.rotation==0 and abs(float(page.mediabox.width)-W)<.1 and abs(float(page.mediabox.height)-H)<.1
        doc.add_page(page)
assert len(doc.pages)==4
doc.add_metadata({'/Title':'PP417 Y4G | SMA 0.20 | A4 review'})
doc.write(str(out/'Y4G-A4.pdf'))
