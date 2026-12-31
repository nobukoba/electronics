from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1550,866),'#edf1f5')
im.paste(Image.open('closed.png').crop((0,113,750,652)),(12,142))
d=ImageDraw.Draw(im)
navy='#163453';green='#067663';blue='#347895'
def txt(x,y,t,n=25,c=navy,a='mm'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',n),fill=c,anchor=a)
txt(50,66,'M61    /    M2 皿ねじ 4本で共締め',36,navy,'lm')
txt(50,135,'外形   58.18 × 59.00 × 16.00 mm',26,navy,'lm')
txt(54,709,'DCジャックは中央、LEMOは10 mmピッチ',25,navy,'lm')
txt(54,776,'基板端から穴中心まで、縦横ともに 2.25 mm',26,green,'lm')
d.rounded_rectangle((778,32,1516,832),23,'white')
txt(1147,74,'基板   49.50 × 54.00 mm    /    電源側が上',25)
x,y=1123,435
d.rectangle((x-247.5,y-270,x+247.5,y+270),fill='#e3f4ef',outline=green,width=3)
for i in range(-260,268,16):
 d.line((x,y+i,x,y+i+8),fill=blue,width=2)
 if abs(i)<245:d.line((x+i,y,x+i+8,y),fill=blue,width=2)
for xx in (x-225,x+225):
 d.line((xx,119,xx,210),fill=blue,width=2)
 for yy in (y-247.5,y+247.5):
  d.ellipse((xx-12.5,yy-12.5,xx+12.5,yy+12.5),fill='white',outline=navy,width=3)
  for a,b in [(18,0),(0,18)]:d.line((xx-a,yy-b,xx+a,yy+b),fill=navy,width=1)
for yy in (y-247.5,y+247.5):
 d.line((x+244,yy,1417,yy),fill=blue,width=2)
 d.line((1392,yy-7,1406,yy+7),fill=blue,width=3)
d.line((1399,y-247.5,1399,y+247.5),fill=blue,width=2)
txt(1455,y,'49.50',23,blue)
d.line((898,130,1348,130),fill=blue,width=2)
for xx in (898,1348):d.line((xx-7,137,xx+7,123),fill=blue,width=3)
d.rectangle((1070,111,1176,148),fill='white')
txt(x,130,'45.00',25,blue)
txt(x,333,'4 × Ø2.50',34,green)
txt(x,540,'穴中心の端距離   2.25',24,green)
txt(1147,767,'取付穴のみ表示   /   単位 mm',22)
im.save('M61.png')
im.resize((775,433)).save('small.png')
