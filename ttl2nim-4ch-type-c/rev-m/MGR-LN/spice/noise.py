"""Rail transfer and four-channel step. Negative rail uses magnitudes."""
from vbus import root,h
from pathlib import Path
import numpy as np,csv
here=Path(__file__).resolve().parent
def base(new,k,rd):
    lines,_=h.circuit('MGP',k,ac=True)
    for j,x in enumerate(lines):
        x=x.replace('sw pump .5','sw pump 5').replace('sw usb .5','sw usb 5')
        if new and x.split()[0] in ('C0','C1','C2','C4','C6'):
            assert abs(float(x.split()[-1][:-1])-4.7*k)<1e-6
            x=x.rsplit(' ',1)[0]+f' {10*k}u'
        lines[j]=x
    lines += [f'Rd port vin {rd}','Ctvs port 0 12p','R3 cmp ref 20k','R4 ref 0 10k',
              f'Cref ref 0 {14 if new else 5}n','Req pump raw 2.5']
    nets=dict(VSW='sw',VUSB='usb',VCMP='cmp',VAMP='amp',VNEG='neg',VREF='ref')
    for r in csv.DictReader(open(root/'MGR/em3d-tp/pads.csv')):
        if r['net']!='GND':
            lines.append(f"C{r['ref']} {nets[r['net']]} 0 .4p")
    return lines
def writer(name,head):
    fp=(here/(name+'.csv')).open('w',newline='')
    w=csv.writer(fp,lineterminator='\n')
    w.writerow(head.split())
    return fp,w
f1,w=writer('transfer','rev scale Rd source Hz cmp_mVpp amp_mVpp ref_mVpp pump_mVpp neg_mVpp')
f2,u=writer('step','rev scale Rd width_us VCMP_V VAMP_V VNEG_V VREF_V cmp_drop_mV amp_drop_mV neg_drop_mV ref_drop_mV')
f3,z=writer('peaks','rev scale Rd max_gain at_Hz max_above100k_gain')
for new in (False,True):
 for k in (.25,.5,1,1.2):
  for rd in (.1,.25):
    pre=['LN' if new else 'TP',k,rd]
    cable=['Rcable s cab .2','Lcable cab port .5u']
    for src in ('port','cable','pump','raw'):
        lines=base(new,k,rd)
        if src=='port':lines+=['Vs port 0 ac 1']
        else:
            lines+=cable+['Vs s 0 ac 1' if src=='cable' else 'Vs s 0 0']
            if src!='cable':lines+=[f'Ip {src} 0 ac 1']
        f,*v=h.run('\n'.join(lines),'ac dec 100 10 10Meg','frequency cmp amp ref pump neg')
        assert len(f)==601 and np.isfinite(v).all()
        if src=='cable':
            m=np.max(np.abs(v),axis=0)
            z.writerow(pre+[max(m),f.real[m.argmax()],max(m[f.real>=99999])])
        for hz in (100,1000,10000,100000,1000000,2000000,5000000,10000000):
            w.writerow(pre+[src,hz,*[round(100*np.interp(hz,f.real,abs(x)),8) for x in v]])
    for width in (1,100,2000):
        lines=base(new,k,rd)+cable+['Vs s 0 4.78','Ia amp 0 .056',
           f'Ic cmp 0 pulse(.01975 .0322 2u 2n 2n {width}u 10m)',
           f'In neg 0 pulse(.056 .1337 2u 2n 2n {width}u 10m)']
        t,*v=h.run('\n'.join(lines),f'tran {min(.5,width/100)}u {width+20}u','time cmp amp neg ref')
        assert t[-1]>(width+19)*1e-6 and np.isfinite(v).all()
        sel=t<=(width+2)*1e-6
        u.writerow(pre+[width,*[round(x[0],6) for x in v],*[round((x[0]-min(x[sel]))*1000,5) for x in v]])
for fp in f1,f2,f3:fp.close()
