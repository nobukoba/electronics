from pathlib import Path
import sys,csv,itertools
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'spice'))
sys.path.insert(0,str(here.parents[1]/'rev-t/variants'))
from compare import *
src=Path(__file__).resolve().parents[1]/"spice"
rc=(5.1,22000,1,27,18,1,3.9)

rlc=t.chosen
root=src
import os,tempfile,shutil,subprocess
from pathlib import Path
def simulate(case):
    variant,v,layout,ps,battery,reg,L,C=case
    cable=int(layout!='direct')
    rb=15

    net=deck(v,battery,step=ps,vreg=reg,stray=.75 if len(v)>10 else .63).replace("Rev T","Rev V").replace('Rb cell raw 15',f'Rb cell raw {rb}')
    net=net.replace('Lpkg drv pin 1n',f'Lpkg drv pin {L}n').replace('Cpin pin vp .55p',f'Cpin pin vp {C}p')
    net=net.replace('XU3 drv','Vs drv sink 0\nXU3 sink').replace('v(diff) v(clk) v(inv) v(drv)','v(diff) i(Vs) v(vin) v(vp)')
    if variant=='option':net=net.replace('p 58n','p 46n')
    if cable:
        table=np.loadtxt(root.parent/'em'/(layout+'.csv'),delimiter=',',skiprows=1)
        z,td=table[(table[:,0]==.005)&(table[:,3]==4.3)][0,-2:]
        length=4.8 if layout=='field' else 4.4
        line=f'''Cvia out vp 0.5p
Lvia out bstart 1.5n
Tpad bstart vp bend vp Z0={z} TD={td*length}p
Lcontact bend jack 0.5n
Ccontact jack vp 0.5p
Tcable jack vp front vp Z0=50 TD={cable/299792458/.66}
Rscope front vp 50
'''
        net=net[:net.index('Cpth')]+line+net[net.index('Ediff'):]
    if variant=='save': (src/f'{variant}-{layout}.cir').write_text(net)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for k in ('132','38'):shutil.copy(run.models/('SN74LVC1G'+k+'.cir'),p)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,i,vi,vo=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
        assert t[-1]>(45e-9 if variant=='option' else 57e-9),(layout,L,C,ps,(p/'run.log').read_text()[-500:])
        time=t*1e9
        pulse=1000*(y[0]-y)
        m=run.measure(time,pulse)
        trace=run.f.aligned(time,pulse,m)
        rms=np.sqrt(np.mean((trace-run.goal)**2))
        front=pulse[:np.argmax(pulse)+1]
        tail=pulse[np.argmax(pulse):]
        return np.r_[m[:5],rms,i.max()*1000,max(np.maximum.accumulate(front)-front),max(tail-np.minimum.accumulate(tail))],trace

here=Path(__file__).resolve().parent
def deck(v,*args,**kw):
    a,b,c,d,r,j,e,l2,rd,hp=v[:10]
    s=rcdeck((a,b,c,d,r,j,e),*args,**kw)
    s=s.replace('Rloss coil mid 2.86',f'Rloss coil mid {j*.035}')
    block=f'L2 pad5 los {l2}n\nRloss2 los lead {l2*.028}\nCpar2 pad5 lead 0.12p\nR5 lead match {max(.001,a)}'
    if rd<1e5:block+=f'\nLd ac damp .35n\nRd damp mid {rd}'
    if hp>.01:block+=f'\nL14 post la .6n\nR14 la lb .1\nC14 lb vp {hp}p'
    s=s.replace(f'R5 pad5 match {a}',block)
    if len(v)>10:
        k,loss,cp=v[10:]
        s=s.replace('Lpad5 mid pad5 0.35n','').replace('L2 pad5 los','L2 mid los').replace(f'Rloss2 los lead {l2*.028}',f'Rloss2 los match {loss}').replace('Cpar2 pad5 lead 0.12p',f'Cpar2 mid match {cp}p').replace('R5 lead match 0.001','').replace('Rd damp mid','R10 damp mid')
        if k:s=s.replace('L2 mid los',f'Kpair L1 L2 {k}\nL2 mid los')
    return s
def sim(row):
    v,ps=row
    return simulate(('trial',v,'direct',ps,3,2.5,1,.55))
def sweep(name,opts,ps):
    with (here/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R5 R6 C9 C10 R9 L1 C12 L2 Rd C14 peak width fall recovery charge rmse mA reverse rebound'.split())
        for case,(m,y) in zip(opts,pool.map(sim,[(row,ps) for row in opts])):
            w.writerow([*case,*np.round(m,5)]);f.flush()
if __name__=='__main__':
    rows=np.loadtxt(here/'linear.csv',delimiter=',',skiprows=1)
    sweep('search.csv',rows[:50,:10],10)
