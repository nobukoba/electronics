"""Compare matched windows against archived dual-via C62 ports."""
import numpy as np,csv,sys,tempfile,subprocess
from pathlib import Path
meshes=['0.1','0.075']
if '--capture' in sys.argv:
 data={}
 for m in meshes:
  p=Path('work',f'pair_{m}_lf')
  log=(p/'solver.log').read_text()
  assert 'end-criteria of -50.00dB reached after' in log
  print(m,log.splitlines()[-3],log.count('Unused primitive'),'unused')
  data[m]=np.stack([np.loadtxt(p/f'port_{a}t_1',comments='%').T for a in 'ui'])
 np.savez_compressed('loop_ports.npz',**data)
old=np.load('../em/ports.npz')
new=np.load('loop_ports.npz')
def inductance(port,end):
 def fft(t,y):
  return np.exp(-2j*np.pi*500e6*t)@(y*(.5+.5*np.cos(np.pi*np.clip((t/end-.8)*5,0,1))))
 v,i=[fft(t,y) for t,y in port]
 return (v/i).imag/np.pi
end=min(min(new[m][0,0,-1],old[f'pair_{m}_lf'][0,0,-1]) for m in meshes)
for m in meshes:
 for t in (.8*end,end):
  a,b=[inductance(p,t) for p in (old[f'pair_{m}_lf'],new[m])]
  delta=b-a
  print(m,t*1e9,a,b,delta)
model=Path('../ac.py').read_text().split('with tempfile.TemporaryDirectory()')[0]
exec(model.replace('lpk,eff,esr):','lpk,eff,esr,L):').replace('Lb b b1 1.2n','Lb b b1 {L}n'))
with tempfile.TemporaryDirectory() as td,open('loop_ac.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow('nH_mm,eff,ESR_mohm,case,L_nH,peak_kHz,peak_mohm_10k_10M,Z100k_mohm,Z1M_mohm,Z10M_mohm'.split(','))
 changes=[]
 for l in (.15,.3,.6):
  for e in (.4,.7,1):
   for esr in (5,15):
    pair=[]
    for label,length,L in [('old',7.41,1.2),('new',7.812,1.2+delta)]:
     z=run(td,46.665,length,l,e,esr,L)
     w.writerow([l,e,esr,label,L,*z])
     pair.append(z)
    changes.append(100*(np.array(pair[1])/pair[0]-1))
 print('percent min max',np.min(changes,axis=0),np.max(changes,axis=0))
