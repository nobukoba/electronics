from field import np,section,solve,here
from PIL import Image, ImageDraw, ImageFont
layers=[section(k) for k in ('gbl','gtl')]
c,x,y,v=solve(layers,4.3,.005)
xx=np.linspace(-3,3,1020);yy=np.linspace(2.4,-.32,462)
a=np.array([np.interp(xx,x,q) for q in v])
b=np.array([np.interp(yy,y,q) for q in a.T]).T
colors=np.array([[10,29,57],[22,86,131],[12,173,176],[237,208,88],[248,90,55]])
def shade(z):
    return np.stack([np.interp(z,np.linspace(0,1,len(colors)),q) for q in colors.T],axis=-1).astype('uint8')
img=Image.new('RGB',(1180,1070),'#f6f8fa')
d=ImageDraw.Draw(img)
def label(x,y,s,size=20,col='#18334b',bold=False,anchor='lm'):
    d.text((x,y),s,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size),fill=col,anchor=anchor)
label(83,45,'Rev L    /    SMA pad cross-section',32,bold=True)
label(83,85,'Potential for 1 V excitation    |    1.53 mm dielectric    |    relative permittivity 4.3')
img.paste(Image.fromarray(shade(b)),(83,115))
for layer,z in zip(layers,(0,1.565)):
    for n,l,r in layer:
        if r<=-3 or l>=3:continue
        X=lambda t:83+(t+3)*170
        Y=lambda t:115+(2.4-t)*170
        d.rectangle((X(max(l,-3)),Y(z),X(min(r,3)),Y(z-.035)),fill='#ffde96' if n=='OUT' else '#dcebf2')
for px,s in [(230,'SHIELD'),(593,'OUT'),(954,'SHIELD')]:label(px,221,s,19,'white',True,'mm')
label(593,427,'FR-4',22,'#d3ebec',True,'mm')
label(593,552,'SHIELD',19,'white',True,'mm')
img.paste(Image.fromarray(shade(np.tile(np.linspace(0,1,320),(16,1)))),(728,596))
label(716,604,'0 V',18,anchor='rm');label(1060,604,'1 V',18)
label(83,604,'Board width shown: 6 mm',18)
label(83,668,'Pulse at the receiver    /    1 m lossless coax',30,bold=True)
t,lo,mid,j,bw,hi=np.loadtxt(here/'traces.csv',delimiter=',',skiprows=1).T
curves=[(mid,'50 ohm','#143959'),(lo,'45 ohm','#168e87'),(hi,'55 ohm','#c04a30'),(bw,'50 ohm + 500 MHz','#895ba5')]
for i,(v,s,col) in enumerate(curves):
    k=86+225*i
    d.line((k,719,k+36,719),fill=col,width=5);label(k+46,719,s,19,col,True)
X=lambda z:90+(z-5)*50
Y=lambda w:780-w*2
for z in range(5,26,5):
    d.line((X(z),760,X(z),1000),'#d7dfe6',2);label(X(z),1020,str(z),18,anchor='mm')
for w in range(-100,1,25):
    d.line((90,Y(w),1090,Y(w)),'#b6c6d6' if w==0 else '#d7dfe6',2);label(77,Y(w),str(w),17,anchor='rm')
label(45,754,'mV',16)
label(590,1048,'Time from CLK edge (ns)',18,anchor='mm')
for v,s,col in curves:
    d.line([(X(q),Y(a)) for q,a in zip(t,v) if 5<=q<=25],col,3)
img.save(here/'section.png')

