"""Summarize completed runs without requiring ngspice."""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
jobs=json.loads((p/'jobs.json').read_text(encoding='utf-8-sig'))
def trace(key,kind):
    return np.genfromtxt(p/f'{key}-{kind}.csv',delimiter=',',names=True)
rows={}
for k,kw in jobs.items():
    with (p/f'{k}.csv').open() as f:
        r=next(csv.DictReader(f))
    assert r.pop('case')==k
    r={a:float(b) for a,b in r.items()}
    assert abs(r['initial_V'])<1e-6 and abs(r['ms']-kw.get('ms',95))<1e-6
    start=trace(k,'start')
    assert abs(start['bus_V'][0])<0.001
    r['last_outside_1V_ms']=-1
    if r['reach1499_ms']>=0:
        idx=np.flatnonzero((np.abs(start['hv_V']-1500)>1)&(start['ms']<1000*kw.get('rel',10)))
        if len(idx):r['last_outside_1V_ms']=start['ms'][idx[-1]]
    if k in ('fault','rush','no_fold'):
        assert r['oc_ms']>0 and r['enable_end']==0
        for a in ('raw_mVpp','sync_mVpp','fundamental_mVpk'):r[a]=''
    else:
        wave=trace(k,'cycle')
        assert abs(np.ptp(wave['mean_removed_mV'])-r['sync_mVpp'])<1e-4
    rows[k]=r
with (p/'summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['case',*rows['base']])
    w.writeheader()
    for k,r in rows.items():w.writerow(dict(case=k,**r))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':10,'svg.fonttype':'none'})
navy,blue,red,green='#13354d','#126494','#cb4e25','#007967'
fig,ax=plt.subplots(2,2,figsize=(12,7.5),layout='constrained')
fig.suptitle('HV01    /    Rev I.2     •     5 V to +1500 V     /     1.5 MΩ load     /     ngspice',color=navy,fontsize=16,fontweight='bold')
for a in ax.flat:
    a.grid(True,alpha=.18)
    a.set_axisbelow(True)
a,b,c,d=ax.flat
for k,color in [('base',blue),('gentle',green)]:
    x=trace(k,'start')
    a.plot(x['ms'],x['hv_V'],color=color,label=str(jobs[k].get('ramp',60))+' ms ramp')
    if k=='base':a.plot(x['ms'],x['set_V']*1000,'--',color=red,lw=1,label='60 ms command')
ins=a.inset_axes([.55,.13,.42,.34])
for k,color,shift in [('base',blue,61.5),('gentle',green,81.5)]:
    x=trace(k,'start')
    ins.plot(x['ms']-shift,x['hv_V'],color=color)
ins.axhline(1500,color=navy,ls=':',lw=1)
ins.set(xlim=(-3,10),ylim=(1495,1509),xticks=[0,5,10],yticks=[1500,1507])
ins.set_title('V vs. ms from ramp end',fontsize=8,pad=3)
ins.tick_params(labelsize=8)
a.set(title='01   Cold start',xlabel='Elapsed time (ms)',ylabel='Output (V)')
for k,color in [('base',blue),('tight',green)]:
    x=trace(k,'end')
    b.plot(x['us'],(x['hv_V']-x['hv_V'].mean())*1000,color=color,label=f"{jobs[k].get('dt',40)} ns max step",lw=1.2)
b.set(title='02   Last four cycles, centered separately',xlabel='Time to end (µs)',ylabel='Output deviation (mV)')
for k,color in [('base',blue),('tight',green),('couple',red)]:
    x=trace(k,'cycle')
    label={'base':'40 ns','tight':'20 ns','couple':'+20 fF'}[k]
    c.plot(x['ns']/1000,x['mean_removed_mV'],label=f"{label}   {rows[k]['sync_mVpp']:.3f} mVpp",color=color)
c.set(title='03   Switching ripple, 200-cycle mean',xlabel='Time in cycle (µs)',ylabel='Output deviation (mV)')
x=trace('fault','trip')
d.plot(x['relative_us'],abs(x['primary_A']),color=blue,label='|Primary|')
d.plot(x['relative_us'],x['rectified_A'],color=green,ls='--',label='Filtered')
d.axhline(2.3,color=red,lw=1,ls=':',label='Trip setting')
d.axvline(0,color=navy,ls='--',lw=1)
d.set(title='04   Fault injection, latch at t = 0',xlabel='Time from latch (µs)',ylabel='Current (A)')
for j in ax.flat:j.legend(frameon=False,fontsize=9)
for ext in ['svg','png']:fig.savefig(p/f'results.{ext}',dpi=145)


