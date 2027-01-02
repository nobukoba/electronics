import numpy as np,csv
from scipy.special import ndtr
from itertools import product
t=np.arange(32000)*.002
rows=[]
for case in ['base','heavy']:
 H=np.load(case+'.npy')[:,:641]
 amp,rt,rs=(247,.6,1000) if case=='heavy' else (350,.30,500)
 d=amp*(.01+1/rs)
 def wave(gap,a,b,t1090):
  v=-np.ones_like(t)
  for i,u in enumerate([8,18+a,18+gap+b,28+gap]):
   v+=2*(-1)**i*ndtr((t-u)*2.563103/t1090)
  return np.fft.irfft(H*np.fft.rfft(v*d)[:641],n=len(t))
 def times(v,q):
  i=np.flatnonzero(np.diff(v>q))
  return t[i]+(q-v[i])*.002/(v[i+1]-v[i])
 for tr in [rt*2.563103/1.683242,1.]:
  for pp in [0,25,50,75,80,100]:
   ds=[];ws=[]
   for g in [2,8]:
    for a,b in product(sorted(set([-pp/2000,pp/2000])),repeat=2):
     delays=[];width=[]
     for v in wave(g,a,b,tr):
      lo,z,hi=[times(v,q) for q in (-100,0,100)]
      ok=len(lo)==len(z)==len(hi)==4
      delays.append((z[1:3]-[18,18+g])*1000 if ok else [np.nan]*2)
      width.append((lo[2]-lo[1])*1000 if ok else np.nan)
     ds.append(delays);ws.append(width)
   jitter=np.ptp(ds,axis=0).max(axis=1)
   rows.append([case,round(tr,5),pp,round(jitter.max(),2),sum(jitter<=100),round(np.min(ws),2)])
   print(*rows[-1],flush=True)
  V=wave(8,0,0,tr)
  vals=[]
  for v,d0 in zip(V,H[:,0].real*d):
   a,b=[times(v,q*d0) for q in [-.8,.8]]
   vals.append([1000*(b[0]-a[0]),1000*(a[a>36][0]-b[b>36][0])])
  print('10-90 ps with 8 ns gap',np.min(vals,0),np.max(vals,0))
with open('sweep.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case drive_10_90_ns input_pp_ps max_pattern_pp_ps count_le100 min_low_ps'.split());w.writerows(rows)
