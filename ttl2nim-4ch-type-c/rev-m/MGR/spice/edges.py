"""Run with TI_MODELS pointing to the TI model archives, see ../../spice/receiver."""
import numpy as np, csv, sys, os
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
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

import board_values
os.chdir(d)
new=board_values.extract()
old=a.g
def signal(v,r,vf,iq,ic,length,width,cap,case,step=5,wave=False):
    c,p,m,out,i=dc(v,r,4,iq,ic,vf)
    a.g=old if case=='MGQ' else new
    a.ci,a.cp,a.co=[a.g[n][-2] for n in ('IN1','LP1','NIM1')]
    a.ci+=1
    a.co+=1
    a.li,a.lo=[a.g[n][-1]+1 for n in ('IN1','NIM1')]
    net=a.net(rf=560,full=True,v=c,rc=430,cf=0,width=width,cl=cap,edge=1.25)
    net=net.replace('LEN=1 ',f'LEN={length} ').replace('lp ref vp 0','lp ref vc 0')
    net=net.replace(f'Vp vp 0 {c}',f'Vc vc 0 {c}\nVp vp 0 {p}').replace('Vm vm 0 -4.45',f'Vm vm 0 {m}')
    if case!='MGQ':
        cin,cout,esl=(.42,.20,.9) if case=='MGR' else (.85,.46,1.8)
        for key,node,pf in [('i','inp',cin),('o','tx',cout)]:
            net+=f'\nLt{key} {node} e{key} {esl}n\nRt{key} e{key} u{key} .55\nCt{key} u{key} 0 {pf}p\n'
    t,x,y,z=a.run(net,f'tran {step}p 65n','time lp rx inv')
    assert t[-1]>64.99e-9 and np.isfinite(y).all()
    if wave:return t*1e9,y
    def crossings(level):
        idx=np.flatnonzero(np.diff((y<level).astype(int)))
        return (t[idx]+(t[idx+1]-t[idx])*(level-y[idx])/(y[idx+1]-y[idx]))*1e9
    lo,hi=crossings(.1*out),crossings(.9*out)
    edges=[hi[0]-lo[0],lo[-1]-hi[-1]] if min(len(lo),len(hi))>=2 else [np.nan]*2
    h=crossings(-.4)
    return [round(float(value),7) for value in [out,min(y),max(abs(z)),min(x),max(x),
           len(crossings(-.2)),len(h),len(crossings(-.6)),*edges,h[0] if len(h) else np.nan,
           h[-1]-h[0] if len(h)>1 else np.nan]]

def sweep():
    cols='V R Vf IQ ICC length_m width_ns pF case step_ps nimDC rxMin diffMax lpMin lpMax hits200 hits400 hits600 leading_ns trailing_ns arrival_ns width400_ns'.split()
    import subprocess,json
    resume='--resume' in sys.argv
    old=list(csv.reader((d/'edges.csv').open()))[1:] if resume else []
    count=0
    with (d/'edges.csv').open('a' if resume else 'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        if not resume:w.writerow(cols+['status'])
        for a0 in [(5,.2,.25,.014,.0049),(4.75,.4,.34,.0156,.007),(5.25,.05,.22,.014,.0049)]:
            for l in [.25,1,2]:
                for cap in [2,5]:
                    for width in [1,2,20]:
                        for case in ['MGQ','MGR','stress']:
                            for step in ([5,2.5] if l==2 and cap==5 and width==20 else [5]):
                                args=(*a0,l,width,cap,case,step)
                                if count<len(old):
                                    assert old[count][:10]==list(map(str,args)) or (old[count][:9]==list(map(str,args[:9])) and 'retry' in old[count][-1])
                                    count+=1
                                    continue
                                if (a0[0]==5.25 and l==.25 and width==2 and cap==2 and case=='stress'):
                                    args=(*args[:-1],2.5)
                                for actual in [args[-1],args[-1]/2]:
                                    try:
                                        runargs=(*args[:-1],actual)
                                        result=subprocess.check_output([sys.executable,'-B',str(Path(__file__).resolve()),'--case',json.dumps(runargs)],timeout=8)
                                        row=json.loads(result.decode().strip().splitlines()[-1])
                                        w.writerow([*runargs,*row,'complete' if actual==step else 'complete retry'])
                                        break
                                    except Exception as e:
                                        if actual!=args[-1]:w.writerow([*runargs,*['']*(len(cols)-len(runargs)),repr(e)])
                                f.flush()
if __name__=='__main__':
    import json
    if '--case' in sys.argv:print(json.dumps(signal(*json.loads(sys.argv[-1]))))
    else:sweep()
