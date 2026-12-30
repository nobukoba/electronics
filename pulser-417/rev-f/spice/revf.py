"""Compare Rev E/F with ngspice. Plot sampled simulation data using Pillow."""
import os, subprocess, tempfile, csv, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parent
out=root/'results'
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
rate=simulate((root/'revf-rate.cir').read_text())
print('rate Hz, period s, idle before/after',rate)
save('rate.csv',[['frequency_Hz','period_s','idle_before_V','idle_after_V'],rate])
def edge(rev,v=3,td=3.5,r=15,vt=.56167,cap=18,rt=180):
    net=(root/'revf-edge.cir').read_text().replace('delay 180','delay '+str(rt)).replace('match 0 18p','match 0 '+str(cap)+'p')
    if rev=='E':
        net=(root.parent.parent/'rev-e/spice/reve-edge.cir').read_text()
    for k,val in dict(BAT=v,TPD=str(td)+'n',RON=r,VTFR=vt,STEPPS='5p').items():
        net,n=re.subn(r'\b'+k+r'=\S+',k+'='+str(val),net)
        assert n==1
    net=net.replace('.end','''.control
set noaskquit
run
wrdata pulse.tsv v(scope)
quit
.endc
.end''')
    (t,y),i=simulate(net)
    t*=1e9
    b=y[0]
    def crossings(frac):
        level=b+(min(y)-b)*frac
        j=np.where(np.diff((y<level).astype(int))!=0)[0]
        assert len(j)==2
        return t[j]+(level-y[j])*np.diff(t)[j]/np.diff(y)[j]
    a,h,z=map(crossings,(.1,.5,.9))
    return (t,y),[round(x,5) for x in (min(y),b-min(y),h[1]-h[0],z[0]-a[0],a[1]-z[1],i*1000,h[0])]
series=[['case','peak_V','swing_V','FWHM_ns','leading_10_90_ns','return_90_10_ns','sink_mA','leading_half_ns']]
traces=[]
for name,opts in [('Rev E',{}),('Rev F',{}),('2.7 V',dict(v=2.7)),('3.2 V',dict(v=3.2)),('TPD 2.5 ns',dict(td=2.5)),('TPD 4.5 ns',dict(td=4.5)),('VT 50%',dict(vt=.50)),('VT 62%',dict(vt=.62)),('RON 10',dict(r=10)),('RON 22',dict(r=22)),('C9 15p',dict(cap=15)),('R2 120',dict(rt=120)),('R2 220',dict(rt=220))]:
    trace,values=edge('E' if name=='Rev E' else 'F',**opts)
    series.append([name]+values)
    print(name,*values)
    if name.startswith('Rev'):traces.append(trace)
save('metrics.csv',series)
x=np.arange(0,40.001,.01)
save('waveforms.csv',[['time_ns','rev_E_V','rev_F_V']]+np.column_stack([x]+[np.interp(x,*tr) for tr in traces]).round(7).tolist())
assert 5.7<series[2][3]<6.3 and .76<series[2][2]<.84 and 1.3<series[2][4]<1.7
W,H=2100,1140
im=Image.new('RGB',(W,H),'#101d2d')
draw=ImageDraw.Draw(im)
def label(x,y,s,size=30,color='#e6edf4',anchor='lm'):
    for f in ['C:/Windows/Fonts/arial.ttf','DejaVuSans.ttf']:
        try:font=ImageFont.truetype(f,size);break
        except OSError:font=ImageFont.load_default()
    draw.text((x,y),s,font=font,fill=color,anchor=anchor)
def X(x):return 170+(x-10)*90
def Y(y):return 300-y*780
green='#46e1bb'
grey='#a4b6cf'
label(100,80,'PP417    /    Negative pulse into 50 ohms',54)
label(1990,82,'ngspice     |     3.0 V     |     5 ns line delay',32,grey,'rm')
for i in range(10,31):
    draw.line((X(i),200,X(i),990),fill='#263a50' if i%2 else '#344b63',width=2)
    if i%2==0:label(X(i),1030,str(i),28,grey,'mm')
for i in range(1,-9,-1):
    y=Y(i/10)
    draw.line((170,y,1970,y),fill='#526982' if i==0 else '#344b63',width=2)
    label(143,y,str(i*100),28,grey,'rm')
label(104,165,'mV',30,grey)
label(1970,1090,'Time (ns)',30,grey,'rm')
for j,col in enumerate(['#ffaf67',green]):
    t,y=traces[j]
    draw.line([(X(a),Y(b)) for a,b in zip(t,y) if 10<=a<=30],fill=col,width=6)
    row=series[j+1]
    label(365+j*800,158,f'{row[0]}     {row[1]:.3f} V     {row[3]:.2f} ns FWHM',34,col)
left=X(series[2][-1]);right=X(series[2][-1]+series[2][3]);mid=Y(-.4)
draw.line((left,mid,right,mid),fill=green,width=3)
for x0 in [left,right]:draw.ellipse((x0-8,mid-8,x0+8,mid+8),fill=green)
label((left+right)/2,mid-42,f'{series[2][3]:.2f} ns',36,green,'mm')
label(170,1090,'Behavioral model    /    Simulated waveforms only',28,grey)
im.resize((1400,760),Image.Resampling.LANCZOS).save(out/'compare.png')
