from PIL import Image,ImageDraw,ImageFont
p=Image.new('RGB',(1680,1450),'#eff4f7')
d=ImageDraw.Draw(p)
def label(x,y,s,n=30,c='#1c3c52'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',n),fill=c)
label(58,24,'M62R  /  USB-C 開口拡大版',43)
label(1068,35,'58.18 × 58 × 16 mm    ｜    未加工基板',26)
p.paste(Image.open('face.png'),(190,87))
label(710,486,'DC 5 V',26)
label(1030,486,'USB-C   15.40 × 8.52 mm',26,'#007f83')
for i,n in enumerate(['angle','plug']):
 p.paste(Image.open(n+'.png'),(i*840,535))
label(62,553,'端子側の外観',30)
label(902,553,'同時接続時のプラグ外形',30)
label(58,1365,'外側の窪み 1.15 mm  ／  内側の幅 9.74 mm',27)
label(890,1365,'USB 14.4 × 7.52 mm   ＋   DC 12 × 11.6 mm',27)
p.save('overview.png');p.resize((840,725),Image.Resampling.LANCZOS).save('small.png')
