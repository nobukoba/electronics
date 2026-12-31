"""Rev MGP. Run with numpy and KiCad 10 ngspice.dll. Units in CSV headers."""
from pathlib import Path
import sys, csv
import numpy as np
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]/'spice/receiver'))
from ng import run


def circuit(version, scale, ron=.052, ac=False):
    mg = version == 'MG'
    sw = version in ('MGP','undamped')
    feed = 'sw' if sw else 'vin'
    p = 'usb' if mg else 'pump'
    lines = []
    caps = [('usb', 4.7), ('cmp', 1 if mg else 4.7), ('amp', 1 if mg else 4.7)]
    if sw:
        caps.append(('vin', 1))
        if ac:
            lines.append(f'Rsw vin sw {ron}')
    if not mg:
        lines.append(f'Rp {feed} pump .5')
        caps.append(('pump', 4.7))
    lines += [f'Rin {feed} usb .5','Rc usb cmp 1','Ra usb amp 1','R8 raw neg 1']
    caps += [('raw',10), ('neg',4.7)] + [('cmp',.1),('amp',.1),('neg',.1)]*4
    for i,(n,c) in enumerate(caps):
        lines += [f'Re{i} {n} e{i} {15.035 if n=="vin" and version=="MGP" else .035}',f'Le{i} e{i} c{i} .6n',
                  f'C{i} c{i} 0 {c*(scale if c>=1 else 1)}u']
    return lines, p


def startup(version, rise, rs=.2, us=.5, scale=1, tr=2540, load=1, volts=5, limit=.2, refine=1):
    lines,p = circuit(version, scale)
    # Capacitive charging and load currents are drawn through the source.
    lines += [f'Vsrc s 0 PWL(0 0 {rise}u {volts})', f'Rs s cable {rs}',f'Ls cable vin {us}u',
              '.options method=gear reltol=0.0001 abstol=1e-10']
    if version in ('MGP','undamped'):
        # 10-90% 5V slope. Approximate turn-on from crossing 1V.
        lines += [f'Vctl ctrl 0 PWL(0 0 {rise/volts}u 0 {rise/volts+tr*1.5}u 6)',
                  'Bsw vin sw I=max(0,min(v(vin),v(ctrl))-v(sw))/.052']
    # Positive magnitude of negative rails. Charge transfer model, not a vendor macro.
    lines += [f'Cfly {p} 0 {scale}u', f'Bc cmp 0 I={.0322 if load else .01975}*min(1,max(0,(v(cmp)-1.5)/1.5))',
              'Ba amp 0 I=.056*min(1,max(0,(v(amp)-1.5)/1.5))',
              f'Bn neg 0 I={.1337 if load else .056}*min(1,max(0,(v(neg)-1.4)/1.5))',
              f'Bp {p} raw I=min({limit},max(0,(v({p})-v(raw))/2.5))*min(1,max(0,(v({p})-2.5)/.2))']
    stop = max(1800, rise+1200, tr*1.5+rise+1000 if version in ('MGP','undamped') else 0)
    step = min(.5, max(.1,rise/30))/refine
    names = 'time vsrc#branch vin cmp amp neg '+p+(' e3' if version=='MGP' else ' vin')
    t,i,v,c,a,n,pv,e = run('\n'.join(lines),f'tran {step}u {stop}u 0 {step}u', names)
    assert t[-1] >= stop*0.999e-6 and np.isfinite([i,v,c,a,n,pv]).all()
    i = -i
    power = 15*((v-e)/15.035)**2
    return [version,rise,rs,us,scale,tr,load,volts,limit,refine, *[round(float(x),6) for x in
            (max(i),t[i.argmax()]*1e6,max(v),max(i[t>1.1*rise*1e-6]),i[-1],c[-1],a[-1],-n[-1],pv[-1],max(power),np.sum(.5*(power[1:]+power[:-1])*np.diff(t)*1e6),t[np.flatnonzero(n>=.9*n[-1])[0]]*1e6,np.sum(.5*(i[1:]+i[:-1])*np.diff(t)*1e6*(t[1:]<=100e-6)))]]



def ripple(out, version, scale, source):
    lines,p = circuit(version, scale, ac=True)
    if source=='pump':
        lines += ['Rcable 0 cab .2','Lcable cab vin .5u',f'Ip {p} 0 ac 1']
    else:
        lines.append('Vport vin 0 ac 1')
    lines += ['Vraw raw 0 0','R3 cmp ref 20k','R4 ref 0 10k','Cref ref 0 .5u']
    f,*v = run('\n'.join(lines),'ac dec 100 10 10Meg','frequency cmp amp ref '+p)
    assert len(f)==601 and np.isfinite(v).all()
    for hz in [100,10000,100000,1000000,1700000,2000000,2300000]:
        out.writerow([version,scale,source,hz,*[f'{100*np.interp(hz,f.real,abs(x)):.7g}' for x in v]])


if __name__ == '__main__':
    with (here/'ripple.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('version scale stimulus Hz VCMP_mVpp VAMP_mVpp VREF_mVpp pumpVin_mVpp'.split())
        for v in ['MG','split','MGP']:
            for scale in [1,.5]:
                for src in ['port','pump']:
                    ripple(out,v,scale,src)
    with (here/'startup.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('version rise_us R_ohm L_uH scale tr_us high source_V pumpLimit_A refine peak_A peak_us VinMax_V peakAfterRamp_A final_A VCMP_V VAMP_V VNEG_V pumpVin_V R51_W R51_uJ neg90_us Q100us_uC'.split())
        for v in ['MG','split','undamped','MGP']:
            for rise in [1,10,100,1000]:
                out.writerow(startup(v,rise))
                f.flush()
        for rise in [1,100]:
            for args in [(.05,.1,1,2540,1,5,.2),(.05,.1,1.1,1800,1,5.25,.3),(.1,2,.5,1800,1,5.25,.3),
                         (.4,1,1.1,3200,1,4.75,.16),(.2,.5,.5,2540,0,5,.2),
                         (.2,.5,1,2540,1,5,.2,2),(.2,.5,1,2540,1,5,.2,4)]:
                out.writerow(startup('MGP',rise,*args))
                f.flush()
