"""Run with TI_MODELS pointing to the TI model archives, see ../../spice/receiver."""
import numpy as np, csv, sys, os
from pathlib import Path
d=Path(__file__).resolve().parent
src=d.parents[1]/'spice/receiver'
os.chdir(src)
sys.path.insert(0,str(src))
import analysis as a

def dc(v,rs,n=4,iq=.014,ic=.0049,vf=.25):
    current=.22
    for _ in range(25):
        sw=v-vf-current*(rs+.052)
        comp=sw
        for _ in range(10):
            drive=(comp-.2)/1500
            cm=4*ic+comp/30000+n*drive
            comp=sw-5*(cm+4*iq)-cm
        amp=sw-5*(cm+4*iq)-4*iq
        sink=4*iq+n*drive*(1+560/97)
        current=cm+4*iq+sink+.001
    return comp,amp,-(sw-8.5*sink),-drive*560*50/97,current

def signal(v,r,vf,iq,ic,length,width,cap):
    c,p,m,out,i=dc(v,r,4,iq,ic,vf)
    net=a.net(rf=560,full=True,v=c,rc=430,cf=0,width=width,cl=cap,edge=1.25)
    net=net.replace('LEN=1 ',f'LEN={length} ').replace('lp ref vp 0','lp ref vc 0')
    net=net.replace(f'Vp vp 0 {c}',f'Vc vc 0 {c}\nVp vp 0 {p}').replace('Vm vm 0 -4.45',f'Vm vm 0 {m}')
    t,x,y,z=a.run(net,'tran 5p 65n','time lp rx inv')
    assert t[-1]>64.99e-9
    def hits(level):
        return np.flatnonzero(np.diff((y<level).astype(int)))
    times=[]
    for frac in [.1,.9]:
        th=out*frac
        idx=hits(th)
        if len(idx):
            j=idx[0]
            times.append((t[j]+(t[j+1]-t[j])*(th-y[j])/(y[j+1]-y[j]))*1e9)
    return [v,r,vf,iq,ic,length,width,cap,*[round(float(z),6) for z in
            (c,p,m,out,i,min(x),max(x),min(y),max(abs(z)),len(hits(-.4)),len(hits(-.6)))],
            round(times[1]-times[0],5) if len(times)==2 else '']

with (d/'signal.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('V R Vf IQ ICC length_m width_ns pF cmp amp neg nimDC amps lpMin lpMax rxMin diffMax hits400 hits600 edge_ns'.split())
    for a0 in [(5,.2,.25,.014,.0049),(4.75,.4,.34,.0156,.007),(5.25,.05,.22,.014,.0049)]:
        for l in [.25,1,2]:
            for cap in [2,5]:
                for width in [1,2,20]:
                    try:w.writerow(signal(*a0,l,width,cap))
                    except Exception as e:w.writerow([*a0,l,width,cap,'incomplete '+repr(e)])
                    f.flush()
