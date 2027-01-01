"""Run with TI_MODELS pointing to the TI model archives, see ../../spice/receiver."""
import numpy as np, csv, sys, os
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d))
src=Path(os.environ['REV'])/'spice/receiver'
os.chdir(src)
sys.path.insert(0,str(src))
import analysis as a

def dc(v,rs,n=4,iq=.014,ic=.0049,vf=.25):
    current=.22
    for _ in range(25):
        sw=v-vf-current*(rs+.0283)
        comp=sw
        for _ in range(10):
            drive=(comp-.2)/1500
            cm=4*ic+comp/30000+n*drive
            comp=sw-4.8*(cm+4*iq)-cm
        amp=sw-4.8*(cm+4*iq)-4*iq
        sink=4*iq+n*drive*(1+560/97)
        current=cm+4*iq+sink+.001
    return comp,amp,-(sw-8.3*sink),-drive*560*50/97,current

import board_values
os.chdir(d)
new=board_values.extract()
old=a.g
def signal(v,r,vf,iq,ic,length,width,cap,case,step=5,wave=False,probe=0,vin=3.3,k=1):
    c,p,m,out,i=dc(v,r,4,iq,ic,vf)
    a.g=old if case=='MGQ' else new
    a.ci,a.cp,a.co=[a.g[n][-2] for n in ('IN1','LP1','NIM1')]
    a.ci+=1
    a.co+=1
    a.li,a.lo=[a.g[n][-1]+1 for n in ('IN1','NIM1')]
    net=a.net(k=k,rf=560,full=True,v=c,rc=430,cf=0,width=width,cl=cap,edge=1.25)
    net=net.replace('LEN=1 ',f'LEN={length} ').replace('lp ref vp 0','lp ref vc 0')
    net=net.replace(f'Vp vp 0 {c}',f'Vc vc 0 {c}\nVp vp 0 {p}').replace('Vm vm 0 -4.45',f'Vm vm 0 {m}')
    if case!='MGQ':
        cin,cout,esl=(.42,.20,.9) if case=='MGR' else (.85,.46,1.8)
        for key,node,pf in [('i','inp',cin),('o','tx',cout)]:
            net+=f'\nLt{key} {node} e{key} {esl}n\nRt{key} e{key} u{key} .55\nCt{key} u{key} 0 {pf}p\n'
    net=net.replace('pulse(0 3.3',f'pulse(0 {vin}')
    if probe:net+=f'\nCprobe q 0 {probe}p\n'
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


if __name__=='__main__':
 import json
 print(json.dumps(signal(*json.loads(sys.argv[-1]))))
