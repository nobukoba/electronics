from PIL import Image,ImageDraw,ImageFont,ImageChops
bg=(239,244,247)
def pair(names,caps,out,h):
 im=Image.new('RGB',(1960,h),bg);d=ImageDraw.Draw(im)
 for i,(f,cap) in enumerate(zip(names,caps)):
  a=Image.open(f+'.png').convert('RGBA')
  rect=a.getbbox() if f in ['top','bottom'] else ImageChops.difference(a.convert('RGB'),Image.new('RGB',a.size,bg)).getbbox()
  a=a.crop(rect);a.thumbnail((925,h-115),Image.Resampling.LANCZOS)
  im.paste(a,(490+980*i-a.width//2,75+(h-80-a.height)//2),a)
  d.text((490+980*i,50),cap,font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',34),fill='#283f55',anchor='mm')
 im.save(out+'.png');im.thumbnail((880,600));im.save(out+'-small.png')
pair(['case-upper','case-lower'],['上面・電源側','底面・反対側'],'M62V-case',890)
pair(['inside-base','inside-lid'],['下ケース内側','上ケース内側'],'M62V-inside',1000)
