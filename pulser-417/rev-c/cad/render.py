from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
def render(data):
    img=Image.new('RGB',(3200,2070),'#f2f5f7')
    draw=ImageDraw.Draw(img)
    def label(x,y,s,n,b=False,c='#193949'):
        try:f=ImageFont.truetype('segoeuib.ttf' if b else 'segoeui.ttf',n)
        except OSError:f=ImageFont.truetype('DejaVuSans.ttf',n)
        draw.text((x,y),s,font=f,fill=c)
    label(90,38,'417   /   POCKET PULSER',64,True)
    label(2300,64,'EXTERIOR STUDY     /     COMMON SCALE',33)
    for j,rev in enumerate('CB'):
        y0=160+j*940
        draw.line((90,y0,3110,y0),'#bdcdd5',3)
        label(90,y0+20,('REV C    /    SOLDER OPTION     ·     CONCEPT','REV B    /    REMOVABLE PANEL     ·     FIT MODEL')[j],41,True)
        label(2440,y0+22,('39 × 28 × 14 mm','45.5 × 28 × 13.6 mm')[j]+'    BODY',37)
        for i,mode in enumerate(['sma','lemo']):
            w,h=1550,850
            x0=50+i*w
            off=y0+80
            zbuf=np.full((h,w),-1e6)
            pixels=np.zeros((h,w,3),np.uint8)
            for col,vs in data[rev+mode]:
                rgb=np.array(list(bytes.fromhex(col)))
                a=np.array(vs).reshape(-1,3,3)
                normals=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
                normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1)[:,None])
                for q,n in zip(a,normals):
                    if n@[-.59,-.69,.42]<=.00001:continue
                    light=.58+.54*max(0,n@[-.53,-.25,.81])
                    shine=max(0,n@[-.33,-.46,.82])**12
                    color=np.clip(rgb*light+shine*(80 if rgb[0]>95 else 21),0,255)
                    x,y,z=q.T
                    X=775+17*(x-16-3*j)-14*(y-14)
                    Y=455-5.9*(x-16-3*j)-7.15*(y-14)-20*z+138
                    Z=-14*x-17*y+10*z
                    l,r=max(0,int(X.min())),min(w,int(X.max())+1)
                    t,b=max(0,int(Y.min())),min(h,int(Y.max())+1)
                    if r<=l or b<=t: continue
                    A=np.array([X,Y,np.ones(3)])
                    if abs(np.linalg.det(A))<1e-7:continue
                    v,u=np.ogrid[t:b,l:r]
                    a1,a2,a3=[k*u+m*v+p for k,m,p in np.linalg.inv(A)]
                    dz=a1*Z[0]+a2*Z[1]+a3*Z[2]
                    mask=(a1>=-1e-6)&(a2>=-1e-6)&(a3>=-1e-6)&(dz>zbuf[t:b,l:r])
                    zbuf[t:b,l:r][mask]=dz[mask]
                    pixels[t:b,l:r][mask]=color
            mask=Image.fromarray((zbuf>-1e6).astype('uint8')*255)
            print(rev,mode,mask.getbbox(),flush=True)
            shadow=mask.filter(ImageFilter.GaussianBlur(32)).point(lambda x:x*.21)
            img.paste('#163548',(x0+18,off+25,x0+18+w,off+h+25),shadow)
            img.paste(Image.fromarray(pixels),(x0,off),mask)
            label(x0+46,off+20,('SMA','LEMO 00')[i],42,True,'#207878')
    img.resize((1600,1035),Image.Resampling.LANCZOS).save(Path(__file__).with_name('exterior.png'))

