from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
root=Path(__file__).resolve().parent
im=Image.new('RGB',(1100,630),'white')
d=ImageDraw.Draw(im)
def title(x,y,t,z=20):
    d.text((x,y),t,font=ImageFont.truetype('arial.ttf',z),fill='#193445')
title(30,16,'Rev S    /    Potential at the bottom copper surface',27)
for x,node,name in [(30,2,'U3 pin 4 to R9'),(570,3,'R9 to C10 and TP9')]:
    f=np.load(root/f'field{node}.npz')
    v=f['v'][::-1]
    rgb=np.stack([np.interp(v,[0,.15,.45,.75,1],a) for a in ([13,20,28,240,255],[32,88,174,181,245],[55,133,169,69,168])],axis=2)
    rgb[f['mask'][::-1]==1]=[45,53,65]
    title(x,65,name)
    im.paste(Image.fromarray(rgb.astype('uint8')).resize((495,495),Image.Resampling.BILINEAR),(x,95))
title(30,600,'15 mm square    /    0.10 mm grid    /    pale yellow = 1 V    /    other conductors held at 0 V',18)
im.save(root/'potential.png')
