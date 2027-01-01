"""Summarize receiver crossings, matched-field sensitivity and mesh variation."""
from response import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def cache(name,g,mask='all'):
    d=np.load(here/'work'/f'{name}-{mask}-{g}.npz')
    return d['t'],d['v']
def stats(tag,case,mask,g,t,v):
    ok=[];rise=[];off=[];low=[];mins=[]
    for ch,y in enumerate(v):
        on=mask=='all' or ch%2==0
        m=metric(t,y)
        rows.append([tag,case,mask,g,ch,int(on),*m])
        if on:
            ok.append(m[0])
            if m[0]:low.append((m[4],ch))
            if m[6]!='':rise.append(m[6])
            if m[6]!='':
                mins.append(y[(t>m[6]+8.5)&(t<m[6]+11+g)].min())
        else:off.append(max(abs(y-y[0])))
    lo,worst=min(low) if low else ('','')
    vals=[tag,case,mask,g,sum(ok),len(ok),lo,worst,max(low)[0] if low else '',round(np.ptp(rise)*1000,2),round(max(off),3) if off else '',round(max(mins),3)]
    summary.append(vals)
    if tag=='circuit' or tag=='plus_fine':print(*vals)
rows=[];summary=[]
hc=transfer('all',np.arange(321)/32,1.55)[0]
hs=transfer('all',np.arange(321)/32,.86)[0]
hf=transfer('fine',np.arange(321)/32,.86)[0]
he=transfer('even',np.arange(321)/32,1.12)[0]
write('mesh.csv','GHz peak_grid_complex_delta peak_window_complex_delta',
      ([k/32,round(max(abs(hf[:,k]-hs[:,k])),6),round(max(abs(hs[:,k]-hc[:,k])),6)] for k in range(321)))
fig,axs=plt.subplots(2,3,figsize=(12,6),sharey=True)
for j,case in enumerate(['base','short_eye','heavy']):
    for g in (1,2):
        for mask in ('all','even'):
            t,v=cache(case,g,mask)
            stats('circuit',case,mask,g,t,v)
            if mask!='all':continue
            for tag,h in [('plus_coarse',hc),('plus_fine',hf),('plus_short',hs)]:
                # Additional matched interconnect stress, not a full cascaded network.
                z=apply(h,v-v[:,:1])+v[:,:1]
                stats(tag,case,mask,g,t,z)
            ax=axs[g-1,j]
            x=t-16
            for y,col,lab in [(v,'#006c91','32-ch circuit'),(apply(hf,v-v[:,:1])+v[:,:1],'#dc641e','+ J1 stress')]:
                ax.fill_between(x,y.min(0),y.max(0),color=col,alpha=.35,label=lab)
                ax.plot(x,y.mean(0),color=col,lw=1.3)
            ax.axhline(-100,color='#333',ls='--',lw=.9)
            ax.axhline(0,color='#777',lw=.6)
            ax.set(xlim=(-1,g+1.1),ylim=(-450,475))
            if g==1:ax.set_title(['Nominal','Reduced swing + skew','Heavy load'][j])
            if j==0:ax.set_ylabel(f'{g} ns gap   /   mV')
            if g==2:ax.set_xlabel('Time from 16 ns (ns)')
            ax.spines[['top','right']].set_visible(False)
axs[1,0].legend(loc='lower left',fontsize=8)
fig.suptitle('SG32   /   Receiver voltage range over 32 simultaneous outputs',fontsize=15)
fig.tight_layout()
fig.savefig(here/'receiver.png',dpi=150)
# Matched ports only. This uses the equal-phase model; odd channels in the even run hold Low.
for g in [1,2]:
    y=np.zeros_like(t)
    for k,u in enumerate([4,14,14+g,24+g]):
        y+=700*(-1)**k*ndtr((t-u)*1.683242/.30)
    for label,h,mask in [('all',hc,'all'),('fine',hf,'all'),('even',he,'even')]:
        z=apply(h,np.tile(y,(32,1)))-350
        stats('port_'+label,'base',mask,g,t,z)
write('channels.csv','model case mask gap_ns ch enabled pass crossings_minus100 crossings_zero crossings_plus100 low100_ns low0_ns first_rise_ns min_mV max_mV',rows)
write('summary.csv','model case mask gap_ns pass enabled min_low100_ns shortest_ch max_low100_ns first_edge_spread_ps peak_off_deviation_mV shallowest_valley_mV',summary)
