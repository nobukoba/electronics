"""Run from any directory with Python, numpy, Pillow and NGSPICE set to the executable."""
import os, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent
results=root/'results'
results.mkdir(exist_ok=True)
deck=(root/'output.cir').read_text().split('.tran')[0]
cases=[(50,15),(75,15),(1000000,15),(50,5),(50,25)]
def simulate():
    lines=['* 417 parallel test fixtures']
    for i,(load,ron) in enumerate(cases):
        model=deck.replace("TD=5n","TD=5n REL=100 ABS=1e20").replace('Rscope scope 0 50',f'Rscope scope 0 {load}').replace('Rdriver drv pad 15',f'Rdriver drv pad {ron}')
        for line in model.splitlines()[1:]:
            words=line.split()
            for k in range(5 if line.startswith('T') else 3):
                if words[k]!='0':
                    words[k]+=str(i)
            lines.append(' '.join(words))
    lines+=['.control','set noaskquit','tran 10p 80n','set wr_singlescale',
            'wrdata wave.dat '+' '.join(f'v(scope{i})' for i in range(len(cases))),
            'quit','.endc','.end']
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=Path(tmp)
        (path/'test.cir').write_text(chr(10).join(lines)+chr(10))
        subprocess.run([os.getenv('NGSPICE','ngspice'),'-n','-b','-o','log.txt','test.cir'],cwd=tmp,stdin=subprocess.DEVNULL,check=True,timeout=30)
        return np.loadtxt(path/'wave.dat',unpack=True)

def metrics(t,y):
    t=t*1e9
    def edges(frac):
        u=y-frac*y.min()
        i=np.flatnonzero(np.diff(np.signbit(u)))
        return t[i]-u[i]*np.diff(t)[i]/np.diff(u)[i]
    a,b=edges(.5)[:2]
    return y.min(),b-a,edges(.9)[0]-edges(.1)[0],y[t>35].max()

rows=['load_ohm,ron_ohm,minimum_V,FWHM_ns,fall_10_90_ns,max_after_35ns_V']
img=Image.new('RGB',(1100,550),'white')
d=ImageDraw.Draw(img)
def label(x,y,s,size=19,color='#263853'):
    try: font=ImageFont.truetype('arial.ttf',size)
    except OSError: font=ImageFont.load_default(size=size)
    d.text((x,y),s,font=font,fill=color)
label(44,18,'417   /   Output at the cable end',30)
label(45,65,'Ideal driver   |   3.3 V   |   50 ohm line   |   5 ns one way   |   ngspice',19)
def X(t): return 100+(t-20)*32
def Y(v): return 145-v*180
for t in range(20,51,5):
    d.line((X(t),110,X(t),469),'#e3e9f1')
    label(X(t)-10,477,str(t))
for i in range(5):
    v=-.4*i if i else 0
    d.line((100,Y(v),1060,Y(v)),'#cad5e3')
    label(40,Y(v)-10,f'{v:.1f}')
label(8,132,'V')
label(515,510,'Time (ns)')
t,*waves=simulate()
for j,(load,ron) in enumerate(cases):
    y=waves[j]
    m=metrics(t,y)
    rows.append(f'{load},{ron},'+','.join(f'{v:.6f}' for v in m))
    if j==0: assert abs(m[0]+.824342)<.0001 and abs(m[1]-8)<.02
    if j<3:
        color=['#006495','#dc620f','#813cb9'][j]
        label(815,235+40*j,['50 ohm','75 ohm','1 Mohm'][j]+f'     {m[0]:.3f} V',21,color)
        d.line([(X(a),Y(b)) for a,b in zip(t*1e9,y) if 20<=a<=50],color,4)
img.save(results/'wave.png')
(results/'results.csv').write_text('\n'.join(rows)+'\n')
print(*rows,sep='\n')
