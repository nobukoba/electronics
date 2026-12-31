"""Stability plot uses the same mc03 circuit with 52 ohm line and 48 ohm receiver."""
from stable_alt import *
from PIL import Image,ImageDraw,ImageFont
def trace(label,cap9,case,z,step):
    for _,j,line,_ in evaluate(label,'p',c9(cap9),[case],True):
        if line!=z:continue
        if case is not None and not j[2].endswith(f'mc{case:02}'):continue
        deck=((out if label.startswith('grid') else folder)/(label+'.cir')).read_text()
        deck=deck.replace('wrdata samples','set numdgt=15\nwrdata samples')
        actual,(_,t,v)=trial(j,deck=deck,line_z=z,steps=[step,1],capture=True)
        assert actual==step
        a=events(t,v,10)
        return t-t[v.argmin()],v,len(a)-1
    raise ValueError(label)
def capture(label):
    ts=np.arange(5,17.001,.005)
    curves=[trace(label,c,3,52,2) for c in (3.9,2.2)]
    print(label,[x[2] for x in curves])
    np.savetxt(out/('mc03-'+label+'.csv'),np.column_stack([ts]+[np.interp(ts,t,v) for t,v,_ in curves]),delimiter=',',header='ns,Y1S_mV,Y1G_mV',comments='',fmt='%.8g')
def draw():
    im=Image.new('RGB',(2400,1250),'#f6f9fb')
    d=ImageDraw.Draw(im)
    ink='#15354a'; red='#b24920';green='#007268';grey='#506c7d'
    def text(x,y,s,size=17,color=ink,bold=False,anchor='lm'):
        d.text((2*x,2*y),str(s),fill=color,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size*2),anchor=anchor)
    def line(coords,c,w=1):
        d.line([(2*x,2*y) for x,y in coords],fill=c,width=w*2)
    text(43,45,'PP417    /    Threshold stability at 5 pF',29,ink,True)
    text(43,88,'1 m cable, 52 ohm line, 48 ohm load     /     matched tolerance case mc03     /     ngspice, 2 ps step',19,grey)
    for x,label in [(90,'grid20_1020'),(675,'grid16_1020')]:
        t,s,g=np.loadtxt(out/('mc03-'+label+'.csv'),delimiter=',',skiprows=1).T
        text(x,145,'0.'+label[4:6]+' mm FDTD mesh',21,ink,True)
        X=lambda u:x+450*(u-7)/5
        Y=lambda v:180+280*(12-v)/26
        for i in range(7,13):
            line([(X(i),180),(X(i),460)],'#dbe4e8')
            text(X(i),485,i,16,anchor='mm')
        for i in [-10,-5,0,5,10]:
            text(x-10,Y(i),i,16,anchor='rm')
            if i==-10:
                for j in range(0,448,12):line([(x+j,Y(i)),(x+j+6,Y(i))],ink,2)
            else:line([(x,Y(i)),(x+450,Y(i))],'#c5d6de')
        for a,c in [(s,red),(g,green)]:
            m=(t>=7)&(t<=12)
            line(list(zip(X(t[m]),Y(a[m]))),c,3)
        text(x+225,523,'Time after peak (ns)',17,anchor='mm')
        text(x+445,148,'mV',17,grey,False,'rm')
    text(88,578,'Y1S     C9 = 3.9 pF',21,red,True)
    text(456,578,'Y1G     C9 = 2.2 pF',21,green,True)
    text(817,578,'Dashed line: -10 mV',19,ink,True)
    im.resize((1200,625),Image.Resampling.LANCZOS).save(out/'comparison.png')
if __name__=='__main__':
    for label in sys.argv[1:]:capture(label)
    if (out/'mc03-grid16_1020.csv').exists():draw()
