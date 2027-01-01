from sweep import cases,period
import numpy as np
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
# Single-ended typ V/T tables into 50 ohms per leg at Vfixture=1.2 V
src=Path('SNLM020/ds90lv031atmtc.ibs').read_text()
def table(pin,direction):
    rows=src.split('[Model]')[1 if pin=='P' else 2].split('['+direction+' Waveform]')[1].split('[')[0].splitlines()
    xy=np.array([line.split()[:2] for line in rows if line.strip() and line.strip()[0].isdigit()],float)
    assert len(xy)>60
    return xy[:,0]*1e9,xy[:,1]
def crossing(t,v,level):
    k=np.flatnonzero(np.diff(v>level))
    return t[k]+(level-v[k])*(t[k+1]-t[k])/(v[k+1]-v[k])
q=np.arange(0,3,.002)
diff=np.interp(q,*table('P','Rising'))-np.interp(q,*table('M','Falling'))
s=(diff-diff[0])/(diff[-1]-diff[0])
q-=crossing(q,s,.5)[0]
grid=np.arange(-5,10,.002)
def calc(dt,save=False):
    d=np.load(f'work/{dt}ps.npz')
    times=d['t']
    records=[]
    traces={}
    for i,(r,skew,g) in enumerate(cases):
        base=i*period+15
        sl=slice(*np.searchsorted(times,[base-14,base+23]))
        t=times[sl]-base
        y=d['y'][sl]
        between=(t>-.1)&(t<g+2.5)
        ymin=y[between].min()
        x=crossing(t,y,.8)
        low=x[2]-x[1] if len(x)==4 else 0
        for threshold in [.8,1.4,2.0]:
            edges=crossing(t,y,threshold)
            assert len(edges) in (2,4)
            # Match driver tpd at 50% differential. No minimum input pulse filtering.
            v=np.full_like(grid,-350.)
            for j,when in enumerate(edges):
                v+=(-1)**j*700*np.interp(grid-when-(1.25 if j%2==0 else 1.18),q,s)
            hits=crossing(grid,v,-100)
            gap=hits[1]-hits[0] if len(hits)==2 else 0
            records.append([r,skew,g,threshold,ymin,low,gap,v.min()])
            if threshold==1.4 and skew==0 and r==2 and g in (1,2):
                traces[g]=[np.interp(grid,t,d[k][sl]) for k in ('a','b','y')]+[v]
    return np.array(records),traces
out,traces=calc(5)
prev,_=calc(10)
print('max gap change',np.max(abs(out[:,6]-prev[:,6])), 'flips',sum((out[:,6]>0)!=(prev[:,6]>0)))
with open('results.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('ramp_ns skew_ns gap_ns threshold_V or_min_V or_below_0p8_ns lvds_below_minus100mV_ns lvds_min_mV'.split())
    w.writerows(out.round(4))
for g in (1,1.5,2,2.5,3,4):
    z=out[(out[:,2]==g)&(out[:,3]==1.4)]
    print(g, z[:,6].round(3), 'center',z[4].round(3), 'low8',sum(z[:,5]>0))
fig,axs=plt.subplots(3,2,figsize=(10,5.8),sharex=True,layout='constrained')
for col,g in enumerate([1,2]):
    a,b,y,v=traces[g]
    top,mid,bot=axs[:,col]
    top.set_title(f'Set gap   {g} ns',loc='left',weight='bold')
    top.plot(grid,a,label='PA8',color='#265d99')
    top.plot(grid,b,label='PA9',color='#bf6020')
    top.legend(loc='upper center',ncol=2,fontsize=8)
    mid.plot(grid,y,color='#157b73')
    mid.axhspan(.8,2,color='#efece3')
    mid.set_ylim(-.2,2.8)
    bot.plot(grid,v,color='#693ba6')
    bot.axhspan(-100,100,color='#efece3')
    bot.set_ylim(-440,440)
    bot.set_xlabel('Time from PA8 falling midpoint (ns)')
    for ax in axs[:,col]:
        ax.set_xlim(-3,7)
        ax.grid(alpha=.18)
    np.savetxt(f'trace-{g}ns.csv',np.column_stack([grid,a,b,y,v])[::5],delimiter=',',header='ns,PA8_V,PA9_V,OR_V,LVDS_mV',comments='',fmt='%.5f')
for ax,name in zip(axs[:,0],['Pad inputs (V)','OR output (V)','LVDS diff. (mV)']):
    ax.set_ylabel(name)
fig.suptitle('Single-channel model   /   2 ns ramps, zero skew, 1.4 V decision, matched load',fontsize=12)
fig.savefig('waveforms.png',dpi=150)

