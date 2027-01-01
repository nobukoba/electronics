import os,sys,csv,json,subprocess
from pathlib import Path
params=dict(Cin=.42,Cout=.2,probe=0,load=2,Rs=50,RL=50,Rin=430,Ro=47,length=1,scale=1,vin=3.3)
if len(sys.argv)>1:
 import numpy as np
 p=json.loads(sys.argv[1]);step=int(sys.argv[2])
 sys.path.insert(0,str(Path('../spice').resolve()))
 import pulse as m
 orig=m.a.net
 def net(**kw):
  kw.update(rs=p['Rs'],rl=p['RL'],rc=p['Rin'],ro=p['Ro'])
  return orig(**kw)
 m.a.net=net
 orig_run=m.a.run
 def run(s,*args):
  for suffix,v in [('i',p['Cin']),('o',p['Cout'])]:
   key=f'Ct{suffix} u{suffix} 0 '
   line,= [l for l in s.splitlines() if l.startswith(key)]
   s=s.replace(line,key+str(v)+'p')
  return orig_run(s,*args)
 m.a.run=run
 t,y=m.signal(5,.2,0,.014,.0049,p['length'],20,p['load'],'MGR',step,True,p['probe'],p['vin'],p['scale'])
 def cross(v):
  k=np.flatnonzero(np.diff((y<v).astype(int)))
  return t[k]+(t[k+1]-t[k])*(v-y[k])/(y[k+1]-y[k])
 hits=cross(-.4);start=hits[0]
 mask=(t>start+13)&(t<start+17)
 dc=np.trapezoid(y[mask],t[mask])/(np.ptp(t[mask])) if hasattr(np,'trapezoid') else np.trapz(y[mask],t[mask])/np.ptp(t[mask])
 lo,hi=cross(.1*dc),cross(.9*dc)
 print(json.dumps([round(float(x),7) for x in (dc,y.min(),y.max(),100*(y.min()/dc-1),hi[0]-lo[0],lo[-1]-hi[-1],start,hits[-1]-start,*[len(cross(-v)) for v in (.2,.4,.6)])]))
else:
 cases=[('base',params)]+[(k+'_'+str(v),dict(params,**{k:v})) for k,a in dict(Cin=[.2,.85],Cout=[.46,1],probe=[1,5,10],load=[5,10,20],Rs=[40,60],RL=[45,55],Rin=[330,510],Ro=[43,51],length=[.25,2],scale=[.8,1.2],vin=[2.4]).items() for v in a]
 with open('circuit.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['case','ps',*params]+('plateau_V min_V positive_peak_V overshoot_pct leading_ns trailing_ns arrival_ns width_ns n200 n400 n600'.split()))
  for name,p in cases:
   for step in (5,2):
    r=subprocess.run([sys.executable,'-B',__file__,json.dumps(p),str(step)],capture_output=True,text=True,timeout=150)
    if r.returncode:raise RuntimeError(r.stderr)
    result=json.loads(r.stdout.splitlines()[-1]);w.writerow([name,step,*p.values(),*result]);f.flush()
