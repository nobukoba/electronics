"""Run in m3/timing after audit.py and ngspice. All channels have the same drive."""
from pathlib import Path
import numpy as np,sys,csv
from scipy.special import ndtr
from itertools import product
from matplotlib import pyplot as plt
sys.path.insert(0,'../../route9')
from response import transfer,crossings
t=np.arange(32000)*.002
f=np.arange(641)/64
if Path('../../route9/fine-ports.npz').exists():
 h=transfer('fine',f,7.5)[0]
 np.save('active.npy',h)
else:h=np.load('active.npy')
fig,ax=plt.subplots(2,3,figsize=(12,6),layout='constrained')
out=[];summary=[];inner=[]
for model,M in [('spice',1),('sensitivity',h)]:
 for row,case in enumerate(['base','heavy']):
  amp,rt,rs=(247,.6,1000) if row else (350,.3,500)
  H=np.load(case+'.npy')[:,:641]*M
  dc=amp*(.01+1/rs)*H[:,0].real
  def wave(times):
   y=-np.ones_like(t)
   for i,u in enumerate(times):y+=2*(-1)**i*ndtr((t-u)*1.683242/rt)
   return np.fft.irfft(H*np.fft.rfft(y*amp*(.01+1/rs))[:641],n=len(t))
  isolated=wave([8,18])
  def edge(v,d,sign):
   a,b=[crossings(t,sign*v,q*d) for q in (-.8,.8)]
   assert len(a)>=2 and len(b)>=2
   u=8 if sign==1 else 18
   return 1000*(b[b>u][0]-a[a>u][0])
  tr,tf=np.array([[edge(v,d,sign) for v,d in zip(isolated,dc)] for sign in [1,-1]])
  assert np.min([tr,tf])>0
  if model=='spice':
   for j,u in enumerate([10,20]):
    mask=abs(t-u)<1.65
    a=ax[row,j];a.plot(t[mask]-u,((isolated[:,mask]/dc[:,None]+1)*50).T,color='#00796a',lw=.65,alpha=.5)
    for q in [10,90]:a.axhline(q,c='gray',ls='--',lw=.7)
    a.set(title=case+'   /   '+['rise','fall'][j],ylabel='Differential swing (%)',xlabel='Relative time (ns)')
  for gap in (1,2,8):
   for a,b in [(0,0),*product([-.05,.05],repeat=2)]:
    V=wave([8,18+a,18+gap+b,28+gap])
    if model=='spice' and gap==2 and a==.05 and b==-.05:
     m=abs(t-21)<2.35
     ax[row,2].plot(t[m]-20,V[:,m].T,color='#bf551f',alpha=.55,lw=.7)
     ax[row,2].axhspan(-100,100,color='#dde5ea',zorder=-1)
     ax[row,2].set(title=case+'   /   2 ns minus 100 ps',ylabel='Differential (mV)',xlabel='Relative time (ns)')
    for ch,v in enumerate(V):
     x=[crossings(t,v,q) for q in [-100,0,100]]
     ok=all(len(u)==4 for u in x)
     low=1000*(x[0][2]-x[0][1]) if ok else np.nan
     delay=(x[1][1:3]-[18,18+gap])*1000 if len(x[1])==4 else [np.nan]*2
     if a==b==0 and gap<=2:
      lo,hi=[crossings(t,v,q*dc[ch]) for q in [-.8,.8]]
      valley=t[np.argmin(np.where((t>19.5)&(t<20.45+gap),v,np.inf))]
      def first(ts,start,end):
       ts=ts[(ts>start)&(ts<end)]
       return ts[0] if len(ts) else np.nan
      fall=1000*(first(lo,18,valley)-first(hi,18,valley))
      rise=1000*(first(hi,valley,24)-first(lo,valley,24))
      inner.append([model,case,gap,ch,fall,rise])
     out.append([model,case,gap,int(1000*a),int(1000*b),ch,int(ok),low,*delay])
  for ch in range(32):
   z=np.array([r[2:] for r in out if r[:2]==[model,case] and r[5]==ch])
   def spread(rows):
    d=rows[:,6:8]
    return [np.ptp(d,axis=0).max(),np.std(d,axis=0).max()] if np.isfinite(d).all() else [np.nan]*2
   nominal=z[(z[:,1]==0)&(z[:,2]==0)]
   stress=z[(z[:,1]==50)&(z[:,2]==-50)]
   summary.append([model,case,ch,tr[ch],tf[ch],*spread(nominal),*spread(z[(z[:,0]>=2)&(z[:,1]!=0)]),*nominal[:2,5],*stress[:2,5]])
  w=np.array([s[3:] for s in summary[-32:]])
  print(model,case,'min/max tr tf DDJpp rms injectedPP rms low1 low2 stressed1 stressed2 ps')
  for col in w.T:
   print((np.round([col.min(),col.max()],2) if np.isfinite(col).all() else 'invalid'),np.isfinite(col).sum())
  print('pass tr/tf',sum(w[:,0]<=1000),sum(w[:,1]<=1000))
for name,head,rows in [('inner','model case gap_ns ch inner_fall_ps inner_rise_ps',inner),('summary','model case ch rise_ps fall_ps pattern_pp_ps pattern_rms_ps injected_pp_ps injected_rms_ps low1_ps low2_ps short1_ps short2_ps',summary),('detail','model case gap_ns fall_shift_ps rise_shift_ps ch split low_ps fall_delay_ps rise_delay_ps',out)]:
 with open(name+'.csv','w',newline='') as fp:
  wr=csv.writer(fp);wr.writerow(head.split());wr.writerows(rows)
fig.suptitle('SG32 M3    /    32 simultaneous channels    /    ngspice receiver model')
fig.savefig('edges.png',dpi=145)
