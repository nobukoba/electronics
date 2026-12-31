from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
root=Path(__file__).resolve().parent
im=Image.new('RGB',(1900,1190),'#f7f9fb')
d=ImageDraw.Draw(im)
def title(x,y,msg,sz,bold=False,c='#143447'):
    d.text((x,y),msg,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',sz),fill=c,anchor='lm')
title(45,57,'PP417    /    REV Y',47,True)
title(530,58,'POCKET PULSER     +     SMA     /     SINGLE COIL',26,True,'#107477')
title(1615,58,'CAD   /   DRAFT',25,True)
for i,(name,msg) in enumerate([('closed','01    Assembled'),('open','02    Exploded view')]):
    x=10+i*940
    im.paste(Image.open(root/'fit'/(name+'.png')),(x,109))
    title(x+33,156,msg,29,True)
title(44,1090,'Case    34.35 x 28.70 x 11.40 mm',33,True)
title(985,1090,'M2 x 4     /     CR2032     /     31.15 x 25.50 mm PCB',31,True)
title(44,1146,'Body dimensions exclude the SMA connector.  Battery clip and component bodies are schematic.  Colours are illustrative.',25)
im.save(root/'assembly.jpg',quality=94,subsampling=0)
