from PIL import Image, ImageFont,ImageDraw
import csv
im=Image.new('RGB',(1230,824),'#f5f8fa')
d=ImageDraw.Draw(im)
def label(x,y,s,size=26,color='#152e43',bold=False,anchor='mm'):
 font=ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if bold else '')+'.ttc',size)
 d.text((x,y),s,font=font,fill=color,anchor=anchor)
label(53,54,'M62M    測定負荷による NIM の立ち上がり変化',35,bold=True,anchor='lm')
label(55,107,'3.3 V 入力  /  各 1 m の同軸  /  50 Ω 終端  /  負パルスの 10–90 % 時間（ns）',23,anchor='lm')
label(55,177,'Q 点の追加容量',23,bold=True,anchor='lm')
label(710,177,'受信端の並列容量（pF）',24,bold=True)
rows=list(csv.DictReader(open('loading.csv')))
assert len(rows)==30
for i,v in enumerate([2,5,8,9,10]):label(330+i*187,228,str(v),25,bold=True)
for i,v in enumerate([0,1,2,2.5,3,5]):
 y=295+i*69
 label(133,y,str(v)+' pF',25,bold=True)
 for j,a in enumerate(rows[5*i:5*i+5]):
  x=330+j*187
  z=float(a['leading_ns'])
  d.rounded_rectangle((x-89,y-31,x+89,y+31),8,fill=('#ccece4' if z<.95 else '#fff0c7' if z<=1 else '#ffdbd2'))
  label(x,y,f'{z:.3f}',27,bold=True)
for j,(c,s) in enumerate([('#ccece4','0.95 ns 未満'),('#fff0c7','0.95 ～ 1 ns'),('#ffdbd2','1 ns 超')]):
 x=55+295*j;d.rectangle((x,707,x+28,735),fill=c)
 label(x+42,720,s,22,anchor='lm')
label(55,778,'ngspice 計算値   |   Q 点は TP21 / TP31 / TP41 / TP51 相当。プローブの接地インダクタンスは未算入。',19,anchor='lm')
im.save('loading.png')
