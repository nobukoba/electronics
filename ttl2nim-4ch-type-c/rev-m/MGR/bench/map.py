"""Run with Pillow and the intermediate pad file from points.py."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,csv
root=Path(__file__).resolve().parent
im=Image.new('RGB',(1920,1440),'#eff4f7')
d=ImageDraw.Draw(im)
ink='#17354c';teal='#08695f';navy='#123846';gold='#ffd377';pink='#ffb5ce'
def text(x,y,t,sz=25,c=ink,b=False,a='lm'):
    font=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',sz)
    d.text((x,y),t,c,font,anchor=a)
def pt(x,y):return round(70+23*x),round(195+23*y)
def at(x,y,t,sz=21,c='white'):text(*pt(x,y),t,sz,c,True,'mm')
text(65,66,'MGR-TP    /    デバッグ測定点',49,ink,True)
text(70,135,'部品面を上にして、USB-C を奥に置く。  IN は左、NIM OUT は右。',27)
text(1840,80,'TTL2NIM    /    4 CH',32,teal,True,'rm')
d.rounded_rectangle([pt(0,0),pt(45.15,50.5)],20,navy)
items=list(csv.reader(open(sys.argv[1])))
for a,r,*v in sorted(items,key=lambda z:z[0]):
    x,y,u,w=map(float,v)
    if r.startswith('TP'):continue
    if a=='body':
        if r.startswith('H'):
            d.ellipse([pt(x+.6,y+.6),pt(u-.6,w-.6)],'#aec3cb')
            d.ellipse([pt(x+1.5,y+1.5),pt(u-1.5,w-1.5)],'#eff4f7')
        else:
            d.rounded_rectangle([pt(max(-1,x),y),pt(min(u,46),w)],4,'#254c60' if r[0]=='J' else '#0c2734','#648796',2)
    elif not r.startswith('H'):
        d.rectangle([pt(x,y),pt(u,w)],'#aac1c6')
for i in range(4):
    y=12+10*i
    at(4,y,'IN '+str(i+1),23);at(41,y,'OUT '+str(i+1),23)
at(21.7,1.45,'USB-C',24)
anchors=[(2,4.5),(11,3.5),(42.6,5.2),(12.5,49),(12.3,45.65),(27,17.4),(37.6,9.35),(29,48.3),(15.5,17.5)]
pts=list(csv.DictReader(open(root/'points.csv')))
for r in pts:
    if r['role'] not in ['bare','signal']:continue
    name=r['mark'];x,y=float(r['x_left_mm']),float(r['y_top_mm'])
    if name.startswith('T'):
        a,b=anchors[int(name[-1])-1];c=gold;rad=13
    else:
        i,j=map(int,name[1:])
        a,b=[(12,13.6),(12,10.5),(23.9,9.8),(28,14.9),(33.8,13.7)][j-1]
        b+=10*(i-1);c=pink;rad=9
    X,Y=pt(x,y);A,B=pt(a,b)
    d.line((X,Y,A,B),c,3)
    d.ellipse([X-rad,Y-rad,X+rad,Y+rad],c,'#041f29',2)
    d.rounded_rectangle([A-30,B-15,A+30,B+15],6,c)
    at(a,b,name,19,navy)
x=1156
d.rounded_rectangle([x,195,1857,1357],22,'white')
x+=37
text(x,250,'専用パッド   /   Ø 1 mm',32,ink,True)
text(x,304,'USB 5 V・全入力 High・各 50 Ω の計算例',23)
for j,(key,net,purpose,volts) in enumerate([
 ('TP1','VSW','起動スイッチ後','+4.70 V'),('TP2','VUSB','分岐フィルタ後','+4.26 V'),
 ('TP4','VCMP','比較器電源','+4.23 V'),('TP5','VREF','入力しきい値','+1.41 V'),
 ('TP6','VAMP','増幅器 正電源','+4.21 V'),('TP7','VNEG','増幅器 負電源','−3.60 V')]):
    y=368+54*j
    d.rounded_rectangle([x,y-19,x+80,y+19],7,gold)
    text(x+40,y,key,23,navy,True,'mm')
    text(x+108,y,net,25,ink,True);text(x+247,y,purpose,24)
    text(1810,y,volts,26,teal,True,'rm')
text(x,703,'TP3・TP8・TP9    共通 GND（0 V）',26,teal,True)
d.line((x,748,1810,748),'#c9d6dd',3)
text(x,805,'信号測定   /   既存の抵抗端子',31,ink,True)
text(x,858,'x はチャンネル番号。右端は抵抗のパッド番号。',23)
for j,(desc,pin) in enumerate([('入力 IN','Rx5  ·  1'),('比較器入力 LP','Rx5  ·  2'),('比較器出力 Q','Rx2  ·  1'),('47 Ω の前 DRV','Rx4  ·  1'),('47 Ω の後 NIM','Rx4  ·  2')]):
    y=925+55*j
    d.rounded_rectangle([x,y-19,x+80,y+19],7,pink)
    text(x+40,y,'Px'+str(j+1),23,navy,True,'mm')
    text(x+110,y,desc,25)
    text(1810,y,pin,25,ink,True,'rm')
text(x,1222,'例    P23 は R22 の 1 番。',25,teal,True)
text(x,1282,'高速測定は近くの GND と低容量プローブを使用。',23)
text(x,1320,'VNEG は負電源。GND クリップを接続しない。',23,'#9b372c',True)
text(70,1396,'位置は基板データから抽出。線は測定位置の引き出し線。部品の輪郭は簡略表示。',22)
im.save(root/'probe-map.png')
