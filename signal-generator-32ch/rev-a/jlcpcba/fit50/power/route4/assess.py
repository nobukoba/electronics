"""Apply matched active 32-pair J1 transmission as a sensitivity calculation."""
from response import transfer,metric,write
import numpy as np
from scipy.special import ndtr
from matplotlib import pyplot as plt
import sys
t=np.arange(32000)*.002
f=np.arange(641)/64
modes={'spice':np.ones((32,len(f)))}
for mode,end in [('all',2.4),('fine',1.8),('fine',2.4),('fine',7.5)]:
 if end>3 and '--short' in sys.argv:continue
 h,r,res=transfer(mode,f,end)
 modes[f'{mode}{end}']=h
 print(mode,end,'abs(H) 1GHz',abs(h[:,64]).min(),abs(h[:,64]).max(),'max load incident to 5 GHz',res[:321].max())
for key in modes:
 if key!='spice':
  print(key,'max |delta H| to 3GHz vs fine2.4',np.max(abs(modes[key][:,:193]-modes['fine2.4'][:,:193])))
detail=[];summary=[]
fig,axes=plt.subplots(2,3,figsize=(13,6.6),layout='constrained',sharey=True)
for ix,case in enumerate(['base','heavy','stress']):
 heavy=ix>0
 amp,rt,rs=(247,.6,1000) if heavy else (350,.30,500)
 tf=np.load(('heavy' if heavy else 'base')+'.npy')[:,:641]
 for gap in (1,1.25,1.5,1.75,2):
  y=-np.ones_like(t)
  for i,u in enumerate([8,18,18+gap-(.2 if ix==2 else 0),28+gap]):
   y+=2*(-1)**i*ndtr((t-u)*1.683242/rt)
  spec=tf*np.fft.rfft(y*amp*(.01+1/rs))[:641]
  for key,h in modes.items():
   vs=np.fft.irfft(spec*h,n=len(t))
   rows=[]
   for ch,v in enumerate(vs):
    m=metric(t,v)
    row=[case,gap,key,ch,*m,round(v[(t>19.55)&(t<20.1+gap)].min(),3)]
    detail.append(row);rows.append(m)
   low=[float(r[4] or 0) for r in rows];zero=[float(r[5] or 0) for r in rows]
   row=[case,gap,key,sum(r[0] for r in rows),sum(r[0] and l>=1 for r,l in zip(rows,low)),min(low),max(low),min(zero),max(zero),low[9],zero[9]]
   summary.append(row)
   if key in ('spice',list(modes)[-1]) and gap in [1,2]:print(*row)
   if key==list(modes)[-1] and gap in (1,2):
    ax=axes[int(gap)-1,ix];mask=(t>=19)&(t<=23.25)
    ax.axhspan(-100,100,color='#edf1f6')
    ax.plot(t[mask]-20,vs[:,mask].T,lw=.6,color='#16808c',alpha=.4)
    ax.plot(t[mask]-20,vs[9,mask],lw=1.2,color='#b13b18',label='CH09')
    ax.axhline(-100,color='#203951',lw=.8,ls='--')
    ax.set_title(['Nominal','Heavy','Heavy + 200 ps loss'][ix]+f'  /  {gap} ns',loc='left')
    ax.text(.04,.05,f'{row[3]}/32 split     {row[4]}/32 low ≥ 1 ns',transform=ax.transAxes)
    ax.set_ylim(-470,470)
    if not ix:ax.set_ylabel('Differential voltage (mV)')
    if gap==2:ax.set_xlabel('Time relative to 20 ns (ns)')
axes[0,0].legend(loc='upper right')
fig.suptitle('SG32    /    SPICE + active J1 response    /    32 simultaneous outputs    /    sensitivity only')
fig.savefig('combined.png',dpi=165)
write('combined.csv','case gap_ns model ch split n_minus n_zero n_plus low_minus_ns low_zero_ns first_ns min_mV max_mV valley_mV',detail)
write('summary.csv','case gap_ns model split low_ge_1 shortest_low longest_low shortest_zero longest_zero ch09_low ch09_zero',summary)
