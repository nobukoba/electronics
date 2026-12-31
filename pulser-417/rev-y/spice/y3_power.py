"""TPS7A02 startup and self-timed pulse trains. Local TI models only."""
import os,tempfile,zipfile,subprocess,shutil,re,csv
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from y3 import net,dst
from y3_std import std
def circuit(*args):
    return net(std,1,block=(dst/'0.2.inc').read_text())


models=Path(os.environ['X_MODELS'])
def simulate(s,timeout=420,stop=.004):
    with tempfile.TemporaryDirectory() as folder:
        p=Path(folder)
        for name in ('SN74LVC1G08.cir','SN74LVC1G132.cir'):
            shutil.copy(models/name,p)
        lib=zipfile.ZipFile(models/'SBVM950.zip').read('tps7a02_03.lib').decode('cp1252').replace('\r','')
        (p/'ldo.lib').write_text(lib,encoding='utf8')
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        (p/'run.cir').write_text(s)
        proc=subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','log','run.cir'],cwd=p,stdout=subprocess.DEVNULL,timeout=timeout)
        log=(p/'log').read_text(errors='ignore')
        if not (p/'samples').exists():raise RuntimeError(log[-900:])
        a=np.loadtxt(p/'samples').T[[0,1,3,5,7,9]]
        if not np.isfinite(a).all() or a[0,-1]<stop-1e-10:raise RuntimeError((a[0,-1],log[-700:]))
        return a
def power(job):
    cell,esr,temp,cap,mode=job
    # Input current is only indicative. Do not double-count F04.
    s=f"""PP417 Y3
.param V_out=2.5
.include ldo.lib
Vcell cell 0 PWL(0 0 10u {cell})
Rb cell vin {esr+.1}
C13 vin 0 {cap}u
Xreg vin vin 0 reg nc TPS7A02_03
Vmon reg vp 0
* F04 already transfers load current in this release
Iq vin 0 25n
Rbulk vp cb .12
C8 cb 0 {cap}u
Rlocal vp dec .05
Cdec dec 0 400n
"""
    if mode=='step':
        s+='Itest vp 0 PULSE(100u 20m 3100u 2n 2n 5n 100u)\nVzero diff 0 0\nRclk clk 0 1\n'
    else:
        net=circuit(0,1,-1,'nom',0)
        s+='.include SN74LVC1G132.cir\n.include SN74LVC1G08.cir\n'
        s+='Ct6 clk vp .15p\nCt7 delay vp .15p\nCt8 inv vp .15p\nLpkg drv pin 1n\nR1 clk sense 100k\nC1 sense 0 1n\n'
        s+='XU1 '+net.split('XU1 ')[1].split('.options')[0]
        if mode=='direct':s=re.sub(r'(?m)^Tcable .*$', 'Rline jack front .001',s)
        if mode=='unplug':s=s.split('Tcable')[0]+'Rline jack front .001\nEdiff diff 0 front vp 1\n'
    s+=f""".options method=gear temp={temp} reltol=.001
.tran 50n 4m
.control
save v(vp) v(diff) v(clk) v(vin) i(Vcell)
set numdgt=12
run
wrdata samples v(vp) v(diff) v(clk) v(vin) i(Vcell)
quit
.endc
.end
"""
    if mode in ('startup','verify'):
        s=re.sub(r'(?m)^Tcable .*$', 'Rline jack front .001',s).replace('.tran 50n 4m','.tran 50n 16m')
    if mode=='verify':
        # Force ngspice breakpoints through the first clock and steady-state windows.
        s=s.replace('.tran 50n 16m','Vsteps tick 0 PULSE(0 1 15m 1n 1n 4n 10n)\nRsteps tick 0 1k\n.tran 50n 16m')
    if mode=='rise':
        s=re.sub(r'(?m)^Tcable .*$', 'Rline jack front .001',s).replace('.tran 50n 4m','.tran 2n 250u 0 2n')
    t,rail,y,clk,vin,current=simulate(s,timeout=1500,stop=.016 if mode in ('startup','verify') else .00025 if mode=='rise' else .004)
    cutoff=.015 if mode in ('startup','verify') else .00001 if mode=='rise' else .003
    valid=t>cutoff
    trig=(y<-0.010)
    edges=t[1:][trig[1:]&~trig[:-1]]
    c=clk>1.25
    rising=t[1:][c[1:]&~c[:-1]]
    e=edges[edges>cutoff]
    peaks=[min(y[(t>=j)&(t<j+20e-9)])*1000 for j in e]
    start=t[rail>2.45]
    return [*job,round(start[0]*1e6,3) if len(start) else '',min(vin[valid]),min(rail[valid]),max(rail[valid]),max(rail),len(edges),len(e),sum(rising>cutoff),min(peaks,default=0),max(peaks,default=0),-np.trapezoid(current[valid],t[valid])/np.ptp(t[valid])*1e6,' '.join('%.6f'%(j*1e6) for j in edges[:40])]

def safe(j):
    try:return power(j)
    except Exception as exc:
        print(j,str(exc)[-220:],flush=True)
        return [*j,'INCOMPLETE']
if __name__=='__main__':
    tests=[(cell,esr,25,c,'step') for cell,esr in [(3.2,10),(3,15),(2.8,25),(2.6,40),(2.4,60),(2,90)] for c in (10,3)]
    tests.extend((cell,esr,temp,10,mode) for cell,esr,temp in [(3.2,10,25),(3,15,25),(2.8,25,0),(2.6,40,70),(2.4,60,25),(2,90,25)] for mode in ['direct'])
    tests.append((3,15,25,10,'unplug'))
    tests.extend((v,r,t,10,'startup') for v,r,t in [(3.2,10,25),(3,15,25),(2.8,25,0),(2.6,40,70)])
    import sys
    check='--verify' in sys.argv
    if check:tests=[(3.2,10,25,10,'rise'),(3,15,25,10,'rise'),(3.2,10,25,10,'verify'),(3,15,25,10,'verify')]
    with ThreadPoolExecutor(5) as pool,(dst/('verify-power.csv' if check else 'power.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('cell_V ESR temp_C bulk_uF mode first_2V45_us vin_min_V rail_min_V rail_max_V max_full_V crossings crossings_window clk_window min_peak_mV max_peak_mV supply_uA_est crossing_times_us'.split())
        for row in pool.map(safe,tests):w.writerow(row);f.flush()
