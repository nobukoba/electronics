"""32 simultaneous active transfer functions + ngspice matched cable fixture."""
from pathlib import Path
import csv,numpy as np, subprocess,tempfile
from scipy.special import ndtr
from response import metric,write
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
f=np.arange(513)/64
t=np.arange(32000)*.002
def calculate(n,end):
 path=Path('work',f'board{n}all')
 packed=Path('../route8/evaluation/board10.npz') if n==8 else Path('board10.npz')
 if path.exists():
  text=(path/'solver.log').read_text(errors='ignore')
  assert 'Unused primitive' not in text and 'Time for' in text
  data={}
  for k in ['u','i']:
   d=[np.loadtxt(path/f'port_{k}t_{i}',comments='%').T for i in range(1,97)]
   frames=min(len(a[0]) for a in d)
   data[k]=np.vstack([d[0][0,:frames]*1e9,*[a[1,:frames] for a in d]])
  np.savez_compressed(packed,**data)
 d=np.load(packed)
 def ft(x):
  ts=x[0];assert ts[-1]>=end
  w=.5+.5*np.cos(np.pi*np.clip((ts/end-.80)*5,0,1))
  return x[1:]@(w[:,None]*np.exp(-2j*np.pi*ts[:,None]*f))
 v=ft(d['u']);i=ft(d['i']);assert np.min(np.max(abs(d['u'][1:65]),axis=1))>1e-5
 a=(v[:64]+50*i[:64])/2
 inc=(a[::2]-a[1::2]).mean(axis=0)
 load=-(v[64:]-100*i[64:])/2
 residual=np.max(abs((v[64:]+100*i[64:])/2/inc))
 h=load/inc
 print('grid',n,'window ns',end,'DC',h[:,0].real.min(),h[:,0].real.max(),'load residual',residual,'peak V',np.max(abs(d['u'][65:]),axis=1).min())
 return h
def cable(name,zc,rl,c):
 # Matched 100-ohm launch: 2 V Thevenin -> 1 V into a matched 100-ohm line.
 net=f"""Cable, matched source
V1 a 0 ac 2
Rs a b 100
T1 b 0 r 0 Z0={zc} TD=1.5n
R1 r 0 {rl}
C1 r 0 {c}p
.control
set wr_singlescale
ac lin 513 1 8G
wrdata out.dat v(r)
quit
.endc
.end
"""
 with tempfile.TemporaryDirectory() as td:
  Path(td,'cable.cir').write_text(net)
  subprocess.run(['ngspice_con','-b','-o','run.log','cable.cir'],cwd=td,check=True,stdout=subprocess.DEVNULL)
  x=np.loadtxt(Path(td,'out.dat'))
  assert np.max(abs(x[:,0]/1e9-f))<1e-6
  return x[:,1]+1j*x[:,2]
def main():
 H={n:calculate(n,1.70) for n in (8,10)}
 short=calculate(10,2.30)
 for a,b in [(H[8],H[10]),(short,H[10])]:
  print('max complex difference 0-3 GHz',np.max(abs(a-b)[:,f<=3]))
 write('field-transfer.csv','grid ch GHz real imag',([n,ch,fr,h.real,h.imag] for n,a in H.items() for ch in range(32) for fr,h in zip(f[::16],a[ch,::16])))
 fig,axs=plt.subplots(2,2,figsize=(11,6.4),layout='constrained',sharey=True)
 rows=[];summary=[]
 for ic,(name,amp,tr,zc,rl,c,shrink) in enumerate([('base',350,.30,100,100,2,0),('stress',247,.60,110,95,5,.20)]):
  cab=cable(name,zc,rl,c)
  for gap in (1,2):
   s=-np.ones_like(t)
   for j,offset in enumerate([8,18,18+gap-shrink,28+gap]):
    s+=2*(-1)**j*ndtr((t-offset)*1.683242/tr)
   spec=np.fft.rfft(s*amp)[:len(f)]*cab
   for n,h in [*H.items(),('10long',short)]:
    vs=np.fft.irfft(h*spec,n=len(t))
    metrics=[metric(t,v) for v in vs]
    for j,m in enumerate(metrics):rows.append([name,gap,n,j,*m])
    low=[float(m[4] or 0) if m[0] else 0 for m in metrics]
    summary.append([name,gap,n,sum(m[0] for m in metrics),sum(l>=1 for l in low),min(low),max(low),low[9],low[22]])
    print(*summary[-1])
    if n!=10:continue
    ax=axs[ic,gap-1];mask=(t>=18.4)&(t<23.5)
    ax.axhspan(-100,100,color='#ffeaca');ax.plot(t[mask]-20,vs[:,mask].T,color='#006b80',lw=.65,alpha=.45)
    ax.plot(t[mask]-20,vs[9,mask],color='#b63b20',lw=1.5,label='CH09')
    ax.set_title(f'{name}   /   {gap} ns     |     {summary[-1][3]}/32 split')
    if not ic:ax.legend()
    if ic:ax.set_xlabel('Time relative to 20 ns (ns)')
    if gap==1:ax.set_ylabel('Differential voltage (mV)')
 fig.suptitle('SG32   /   board-scale thin-wire FDTD + cable   /   screening only')
 fig.savefig('field.png',dpi=155)
 write('field.csv','case gap_ns grid ch split edges_m100 edges_zero edges_p100 low_m100 low_zero first_zero min_mv max_mv',rows)
 write('field-summary.csv','case gap_ns grid split valid_low_ge1 min_low max_low CH09 CH22',summary)
if __name__=='__main__':main()

