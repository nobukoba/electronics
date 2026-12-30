"""Compare Rev E/F with ngspice. Plot sampled simulation data using Pillow."""
import os, subprocess, tempfile, csv, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parent
out=root
out.mkdir(exist_ok=True)
def simulate(net):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        (p/'run.cir').write_text(net)
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-n','-o','run.log','run.cir'],cwd=p,timeout=20,check=True,stdout=subprocess.DEVNULL)
        log=(p/'run.log').read_text(errors='replace')
        def read(k):
            return float(re.search(r'(?mi)^'+k+r'\s*=\s*([-+.e0-9]+)',log)[1])
        if (p/'pulse.tsv').exists():return np.loadtxt(p/'pulse.tsv').T,read('current')
        return [read(k) for k in ['f_hz','period','idle_before','idle_after']]
def save(name,rows):
    with (out/name).open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)

metrics=[['scenario','peak_mV','swing_mV','FWHM_ns','lead_ns','return_ns','negative_lobe_pC','peak_time_ns']]
data=[]
for name,battery,delay in [('NIM',3,3.5),('PMT',3,3.5),('PMT_low',2.7,3.5),('PMT_high',3.2,3.5),('fast_gate',3,2.5),('slow_gate',3,4.5)]:
    net=(root.parent/'spice/revf-edge.cir' if name=='NIM' else root/'pmt.cir').read_text()
    net=net.replace('BAT=3 ',f'BAT={battery} ').replace('TPD=3.5n',f'TPD={delay}n').replace('STEPPS=10p','STEPPS=5p').replace('.end','''.control
set noaskquit
run
wrdata pulse.tsv v(scope)
quit
.endc
.end''')
    (t,v),_=simulate(net)
    t*=1e9
    v*=1000
    amp=v[0]-v.min()
    y=(v[0]-v)/amp
    def cross(a):
        j=np.where(np.diff((y>a).astype(int)))[0]
        assert len(j)==2
        return t[j]+(a-y[j])*np.diff(t)[j]/np.diff(y)[j]
    l,h,r=cross(.1),cross(.5),cross(.9)
    q=np.trapezoid(np.maximum(0,y)*amp,t)/50
    metrics.append([name]+[round(float(b),4) for b in (v.min(),amp,h[1]-h[0],r[0]-l[0],l[1]-r[1],q,t[y.argmax()])])
    data.append((t,v,y))
save('metrics.csv',metrics)
for row in metrics:print(*row)
grid=np.arange(0,45,.01)
save('traces.csv',[['t_ns','NIM_mV','PMT_mV']]+np.column_stack([grid]+[np.interp(grid,t,v) for t,v,y in data[:2]]).round(5).tolist())
W,H=2040,1100
img=Image.new('RGB',(W,H),'#0f1f30')
d=ImageDraw.Draw(img)
def label(x,y,s,n=29,color='#e3ebf4',anchor='lm'):
    for f in ['C:/Windows/Fonts/arial.ttf','DejaVuSans.ttf']:
        try:font=ImageFont.truetype(f,n);break
        except OSError:font=ImageFont.load_default()
    d.text((x,y),s,font=font,fill=color,anchor=anchor)
green='#54dfc6'
gold='#ffb772'
grey='#acbfd2'
label(95,88,'PP417    /    PMT-like test pulse',58)
label(1945,88,'ngspice    /    3 V    /    50 ohms',34,grey,'rm')
for k,x in enumerate([165,1155]):
    label(x,210,['Output voltage  (mV)','Shape comparison  (% of peak)'][k],37)
    for j in range(7):
        yy=305+97*j
        d.line((x,yy,x+744,yy),fill='#344a62',width=2)
        label(x-15,yy,str(-20*j),27,grey,'rm')
    for j in range(7):
        xx=x+124*j
        d.line((xx,290,xx,887),fill='#344a62',width=2)
        label(xx,925,str(12+3*j),27,grey,'mm')
    label(x+744,978,'Time (ns)',25,grey,'rm')
    for i in ([1] if not k else [0,1]):
        t,v,a=data[i]
        d.line([(x+(u-12)*124/3,305-4.85*b) for u,b in zip(t,-100*a if k else v) if 12<=u<=30],fill=[gold,green][i],width=6)
    if not k:
        for j,s in enumerate(['Peak     %.1f mV'%metrics[2][1],'FWHM     %.2f ns'%metrics[2][3],'Charge     %.2f pC'%metrics[2][6]]):label(625,601+j*52,s,27,green)
    else:
        label(1660,596,'Rev F   /   NIM',28,gold)
        label(1660,646,'PMT option',28,green)
label(95,1030,'Simulated signals only     /     10-90% leading edge and 90-10% recovery measured from baseline',26,grey)
img.resize((1360,733),Image.Resampling.LANCZOS).save(out/'pulse.png')
