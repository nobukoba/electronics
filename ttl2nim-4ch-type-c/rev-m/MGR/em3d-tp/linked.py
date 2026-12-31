"""One-way source/receiver co-analysis, with simultaneous matched lines and port reflections."""
import numpy as np,csv,sys,os,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
rev=Path(os.environ['REV_M']).resolve() if 'REV_M' in os.environ else here.parents[1]
sys.path.insert(0,str(rev/'MGR/spice'))
import edges as e
a=e.a
a.g=e.new
a.cp,a.cq=[a.g[n+'1'][-2] for n in ['LP','Q']]  # retain extracted feedback matrix for SUM and DRV
a.ls=a.g['SUM1'][-1]
os.chdir(here)
N=10000
t=np.arange(N)*.01
f=np.arange(501)*1e7
s=2j*np.pi*f
def readS(path):
 with zipfile.ZipFile(path) as z:
  lines=z.read(z.namelist()[0]).decode().splitlines()
 data=np.fromstring(' '.join(l for l in lines if not l.startswith(('!','#'))),sep=' ').reshape(500,-1)
 assert np.allclose(data[:,0],f[1:])
 M=np.zeros((501,16,16),complex)
 M[1:]=(data[:,1::2]+1j*data[:,2::2]).reshape(500,16,16)
 for j in range(16):M[0,j,j^1]=1
 return M
def transfer(M,length,cap,probe=None):
 # 0,2,4,6: 50 ohm generator via a matched line. 1,3,5,7: loaded comparator branch.
 z=np.full((501,16),50,dtype=complex)
 L=a.g['LP1'][-1]*1e-9
 C=(1+a.g['LP1'][-2])*1e-12
 lp=1/(1+s*C*(430+s*L))
 z[:,1:8:2]=(1/(.0001+s*C*lp))[:,None]
 z[:,9::2]=47
 if probe:
  node,pf=probe
  if node=='IN':z[:,5]=1/(1/z[:,5]+s*pf*1e-12)
  if node=='LP':
   cp=C+pf*1e-12
   z[:,5]=1/(.0001+s*cp/(1+s*cp*(430+s*L)))
  if node=='NIM':z[:,13]=1/(1/47+s*pf*1e-12)
 delay=np.exp(-s*length*5e-9)
 end=1/(.02+s*cap*1e-12)
 rl=(end-50)/(end+50)
 gamma=(z-50)/(z+50)
 gamma[:,8::2]=(rl*delay**2)[:,None]
 # a = g + diag(gamma) S a.  z and generator voltages referenced to 50 ohms.
 g=np.zeros((501,16,8),complex)
 for i in range(4):
  g[:,2*i,i]=delay/2
  g[:,9+2*i,4+i]=(50/47)*z[:,9+2*i]/(50+z[:,9+2*i]) if probe else 50/97
 A=np.eye(16)-gamma[:,:,None]*M
 inc=np.linalg.solve(A,g)
 back=M@inc
 return (inc+back)[:,1:8:2,:],back[:,8::2,:]*((1+rl)*delay)[:,None,None],lp,np.linalg.cond(A).max()
def ts(F):return np.fft.irfft(F,n=N,axis=0)
def fs(w):return np.fft.rfft(w,axis=0)[:501]
def active(wave,supply,width,probe=None):
 c,p,m,nom,i=e.dc(*supply[:2],4,*supply[3:],supply[2])
 net=a.net(rf=560,full=True,v=c,rc=430,cf=0,width=width,edge=1.25)
 net=net.replace('lp ref vp 0','lp ref vc 0').replace(f'Vp vp 0 {c}',f'Vc vc 0 {c}\nVp vp 0 {p}').replace('Vm vm 0 -4.45',f'Vm vm 0 {m}')
 # Deliver pad voltage from the passive model. The 10k, TVS and launches are already accounted for.
 net='Rin inp lp0 '+net.split('Rin inp lp0 ',1)[1]
 net=net.split('Lo drive tx ',1)[0]+'Rload drive 0 50\n.options reltol=0.0005\n'+a.opa
 if probe:
  node,pf=probe
  q={'LP':'lp','Q':'q','DRV':'dr','NIM':'drive'}.get(node)
  if q:net+=f'\nCprobe {q} 0 {pf}p\n'
 points=[f'{t[k]:.2f}n {wave[k]:.9g}' for k in range(0,6001,2)]
 net='Vpad inp 0 PWL(\n'+'\n'.join('+ '+' '.join(points[j:j+20]) for j in range(0,len(points),20))+'\n+ )\n'+net
 tt,driver,lp,inv=a.run(net,'tran '+os.getenv('TSTEP_PS','5')+'p 60n','time dr lp inv')
 assert tt[-1]>=59.99e-9 and np.isfinite([lp,driver,inv]).all()
 return np.interp(t,tt*1e9,driver),min(lp),max(lp),max(abs(inv)),nom
def hits(y,threshold):
 j=np.flatnonzero(np.diff((y<threshold).astype(int)))
 return t[j]+.01*(threshold-y[j])/(y[j+1]-y[j])
def run(M,supply,length,cap,width,active_ch,record=None):
 inc,out,lp,cond=transfer(M,length,cap)
 pulse=3.3*np.clip(np.minimum((t-8)/1.25,(10.5+width-t)/1.25),0,1)
 excite=np.zeros((len(f),8),complex)
 excite[:,active_ch]=fs(pulse)[:,None]
 inpad=ts(np.einsum('fij,fj->fi',inc,excite))
 info={}
 for j in active_ch:
  driver,*info[j]=active(inpad[:,j],supply,width)
  excite[:,4+j]=fs(driver-driver[0])
 rx=ts(np.einsum('fij,fj->fi',out,excite))
 lin=ts(np.einsum('fij,fj->fi',inc,excite)*lp[:,None])
 if record is not None:record.append((t,pulse,inpad,rx))
 for j in range(4):
  pre=[supply[0],length,cap,width,''.join(str(i+1) for i in active_ch),j+1,round(cond,3)]
  y=rx[:,j]
  if j not in active_ch:
   yield pre+['quiet']+[round(float(x),4) for x in [abs(lin[:,j]).max()*1e6,abs(y).max()*1e6]]+['']*11
   continue
  low,high,diff,nom=info[j]
  h10=hits(y,nom*.1);h90=hits(y,nom*.9);h=hits(y,-.4)
  rise=h90[0]-h10[0] if len(h10) and len(h90) else np.nan
  fall=h10[-1]-h90[-1] if min(len(h10),len(h90))>=2 else np.nan
  yield pre+['active','','']+[round(float(x),7) for x in
    [low,high,diff,nom,y.min(),len(hits(y,-.2)),len(h),len(hits(y,-.6)),rise,fall,h[-1]-h[0] if len(h)>=2 else np.nan]]
def cases():
 for supply in [(5,.2,.25,.014,.0049),(4.75,.4,.34,.0156,.007),(5.25,.05,.22,.014,.0049)]:
  for length,cap in [(.25,2),(1,2),(2,5)]:
   for width in (1,2,20):
    for group in ([2],[0,1,3],[0,1,2,3]):
     yield supply,length,cap,width,group
if __name__=='__main__':
 import subprocess,json
 if len(sys.argv)>1:
  M=readS(here/'MGR-TP-s16p.zip')
  args=list(cases())[int(sys.argv[1])]
  results=list(run(M,*args))
  print(json.dumps(results))
 else:
  from concurrent.futures import ThreadPoolExecutor
  def solve(index,step):
   data=subprocess.check_output([sys.executable,'-B',str(here/'linked.py'),str(index)],timeout=45,env=dict(os.environ,TSTEP_PS=step))
   rows=json.loads(data.decode(errors='replace').strip().splitlines()[-1])
   assert len(rows)==4
   return [r+[step] for r in rows]
  with ThreadPoolExecutor(int(os.getenv('WORKERS','6'))) as pool:
   jobs=[pool.submit(solve,i,'5') for i,_ in enumerate(cases())]
   with open('linked.csv','w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow('V length_m load_pF width_ns driven observed condition role quiet_lp_uV quiet_rx_uV lpMin lpMax invMax nominal rxMin hits200 hits400 hits600 lead_ns tail_ns width400_ns step_ps'.split())
    for index,job in enumerate(jobs):
     try:
      w.writerows(job.result())
     except Exception as ex:
      print('unfinished',index,ex,flush=True)
      for step in ['2.5','4','2','3']:
       try:
        w.writerows(solve(index,step))
        break
       except Exception as ex:
        print(index,step,ex,flush=True)
      else:raise RuntimeError(index)
     file.flush()
