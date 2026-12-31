from pathlib import Path
import numpy as np,os,csv,subprocess,tempfile,shutil,re
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
models=Path(os.environ['X_MODELS'])
def run(item, *, line=None, netlist=None, preview=False):
    name,vals=item
    s=(here/'Y.cir').read_text() if netlist is None else netlist
    if preview:s=s.replace("10p 160n","10p 55n")
    for k,v in vals.items():
        if k=='temp':s=s.replace('temp=25',f'temp={v}');continue
        if k=='dual':
            s=s.replace('R_L2 pad5 match 10','L2 pad5 los 27n\nRcoil2 los match 1.0603\nCcoil2 pad5 match .06853p\nR10 ac mid 1k\nC14 post vp 10p').replace('match vp 3900','match vp 22000').replace('c12 vp 1p','c12 vp 10p').replace('vp 6.8p','vp 10p')
            continue
        if k=='long':
            s=s.replace('10p 160n','15p 1500n');continue
        if k in ('Bf','Cjc','Cje','Tf','Tr','Rb','Rc','Re'):
            s,n=re.subn(r'\b'+k+r'=\S+',k+'='+str(v),s);assert n==1;continue
        if k=='step':
            s=s.replace('.tran 10p ',f'.tran {v}p ');continue
        if k=='vreg':
            s=s.replace('min(2.5,',f'min({v},').replace('PULSE(2.5 ',f'PULSE({v} ');continue
        if k=='board':
            s=re.sub(r'(?m)^(C(?:pcb|couple)\d+ \S+ \S+ )([0-9.]+)p',lambda m:m[1]+str(float(m[2])*v)+'p',s);continue
        s,n=re.subn('(?m)^('+k+r' \S+ \S+ )\S+',lambda m:m[1]+str(v),s)
        assert n==1,k
    if line is not None:
        length,z,cap=line
        cable=f'Tcable jack vp front vp Z0={z} TD={length*5.054001442396243e-9}'
        if cap:
            cable+=f'\nCinstrument front vp {cap}p'
        s,n=re.subn('(?m)^Tcable .*$',cable,s)
        assert n==1
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for f in ('SN74LVC1G08.cir','SN74LVC1G132.cir'):shutil.copy(models/f,p)
        (p/'run.cir').write_text(s)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,stdout=subprocess.DEVNULL)
        if not (p/'samples.tsv').exists():raise ValueError((p/'run.log').read_text(errors='ignore')[-900:])
        raw=np.loadtxt(p/'samples.tsv').T
        t=raw[0];y,i,g,d,ig,ib=raw[1::2]
        t*=1e9
        if t[-1]<(1499.99 if 'long' in vals else (54.99 if preview else 159.99)):print(name,'fail',t[-1]);return
        a=(y[0]-y)*1000;j=a.argmax();pk=a[j]
        def cross(f,right=False):
            q=a[j:] if right else a[:j+1][::-1]
            k=np.where(q<=pk*f)[0]
            if not len(k):return np.nan
            k=k[0];u=1 if right else -1
            return np.interp(pk*f,[q[k],q[k-1]],[t[j+u*k],t[j+u*(k-1)]])
        q=a[:j+1]
        m=np.array([pk,cross(.5,True)-cross(.5),cross(.9)-cross(.1),cross(.1,True)-cross(.9,True),max(np.maximum.accumulate(q)-q),-min(a),max(abs(i))*1000,max(abs(ig))*1000,min(d),max(g),max(abs(ib))*1000])
        m=np.append(m,-max(a[(t-t[j]>=15)&(t-t[j]<=50)]))
        if name.startswith('audit'):
            dt=np.diff(t)
            q=abs(ig)>0.008
            print(name,np.round(m,4),'U3 >8mA total ps',round(dt[q[:-1]].sum()*1000,2),'peak after 0.25ns',round(max(abs(ig[t>t[abs(ig).argmax()]+.25]))*1000,2),'mA; mV at ns',[(u,round(float(np.interp(u,t-t[j],-a)),4)) for u in (30,100,500,1000) if u<t[-1]-t[j]],flush=True)
        if name.startswith('save'):np.savetxt(here/(name+'.csv'),np.c_[t-t[j],-a,i*1000,ig*1000,g,d,ib*1000][::3],delimiter=',',header='ns,mV,Q1_mA,U3_mA,base_V,collector_V,R11_mA',comments='',fmt='%.7g')
        if line is not None:
            return m,t,-a
        return m
def sweep(cases):
    with ThreadPoolExecutor(4) as pool:
        for (name,params),m in zip(cases,pool.map(run,cases)):
            print(name,m.round(2) if m is not None else 'FAILED',flush=True)
