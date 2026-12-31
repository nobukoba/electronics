"""Rev M CH1 fabrication sensitivity. Run in spice/receiver."""
import csv, json, itertools
from pathlib import Path
import numpy as np
import analysis as a
import coax
from field import solve
base=a.extract()
cs,cd=a.cs,a.cd
cable=coax.net(json.loads(Path('coax.json').read_text())['1.0'])
def configure(scale,h,er):
 fields={w:solve(w*scale,h,er) for w in (.25,.35)}
 for key,(length,clear,_,plate,_,_) in base.items():
  w=.35 if key.startswith(('IN','NIM')) else .25
  c,l=fields[w][6:8]
  pad=plate*(er/4.4)*(.21/h)
  a.g[key]=[length,clear,clear*c,pad,clear*c+pad,length*l]
 a.ci,a.cp,a.cq,a.co=[a.g[key+'1'][-2] for key in ('IN','LP','Q','NIM')]
 a.li,a.ls,a.lo=[a.g[key+'1'][-1] for key in ('IN','SUM','NIM')]
 a.ci+=1
 a.co+=1
 a.li+=1
 a.lo+=1
 # Preserve the 3D nominal values and apply only the incremental 2D change.
 a.cs=cs+(a.g['SUM1'][-2]-base['SUM1'][-2])
 a.cd=cd+(a.g['DRV1'][-2]-base['DRV1'][-2])
 return [scale,h,er,fields[.35][5],fields[.25][5],a.ci,a.li,a.co,a.lo,a.cs,a.cd]
def pulse(cl,dt):
 net=a.net(full=True,edge=1.25,cl=cl)
 net=net.replace('Oin a 0 b 0 coax','Xinput a b coax').replace('Oline tx 0 rx 0 coax','Xoutput tx rx coax').replace('.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)',cable)
 t,v=a.run(net,f'tran {dt}p 65n 0 {dt}p','time rx')
 assert t[-1]>64.99e-9 and np.isfinite(v).all()
 t=t*1e9-10.10548
 idle=v[(t>.5)&(t<1.9)].mean()
 on=v[(t>21)&(t<23)].mean()
 n=(v-idle)/(on-idle)
 def cross(x):
  i=np.flatnonzero(np.diff(n>x))
  assert len(i)==2,(x,len(i))
  return t[i]+(x-n[i])*(t[i+1]-t[i])/(n[i+1]-n[i])
 d=cross(.9)-cross(.1)
 return [cl,dt,d[0],-d[1],on,v.min(),v.max(),*(np.count_nonzero(np.diff(v<x)) for x in (-.2,-.4,-.6))]
if __name__=='__main__':
 with open('tolerance.csv','w',newline='') as f:
  w=csv.writer(f)
  w.writerow('width_ratio h_mm er Z_io_ohm Z_internal_ohm Ci_pF Li_nH Co_pF Lo_nH Cs_pF Cd_pF load_pF step_ps fall_ns rise_ns plateau_V min_V max_V crossings_m200 crossings_m400 crossings_m600'.split())
  for i,j,k in sorted(itertools.product((-1,0,1),repeat=3),key=lambda x:sum(map(abs,x))):
   if abs(i)+abs(j)+abs(k)==2:continue
   row=configure(1+.2*i,.21+.021*j,4.4+.3*k)
   for cl in (2,5):
    for dt in (3,6):
     w.writerow(row+pulse(cl,dt))
     f.flush()
