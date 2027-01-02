"""Time-stamped ports with separate Yee time offsets. No assumption of full-board convergence."""
import numpy as np,csv,re,sys,tempfile,subprocess
from pathlib import Path
names=['one','pair']
mesh=['0.1','0.075']
cases=[f'{t}_{m}{s}' for s in ('','_lf') for m in mesh for t in names]
def load(case):
 p=Path('work',case)
 log=(p/'solver.log').read_text()
 assert 'iterations with' in log,case
 n,ne=re.search(r'Time for (\d+) iterations with (\d+)',log).groups()
 db=re.findall(r'Energy:.*?\((.*?)dB',log)[-1].replace(' ','')
 if case.endswith('_lf'):assert 'end-criteria of -50.00dB reached after' in log,case
 print(case,n,ne,db,'limit' if 'Warning: Max.' in log else 'ended')
 return np.stack([np.loadtxt(p/f'port_{a}t_1',comments='%').T for a in 'ui'])
if '--capture' in sys.argv:
 np.savez_compressed('ports.npz',**{case:load(case) for case in cases})
ports=np.load('ports.npz')
def Z(case,end,f):
 def transform(t,y):
  assert t[-1]*1e9>=end-.003,(case,end,t[-1])
  w=.5+.5*np.cos(np.pi*np.clip((t*1e9/end-.8)*5,0,1))
  return np.exp(-2j*np.pi*f*1e6*t)@(y*w)
 v,i=[transform(t,y) for t,y in ports[case]]
 return v/i
with open('result.csv','w',newline='') as h:
 w=csv.writer(h)
 w.writerow(['mesh_mm','band_GHz','end_ns','freq_MHz','one_nH','pair_nH','difference_nH','Re_one_ohm','Re_pair_ohm'])
 for s in ('','_lf'):
  for m in mesh:
   end=min(ports[f'{t}_{meshcode}{s}'][0,0,-1]*1e9 for t in names for meshcode in mesh)
   for window in ([.75,.95] if not s else [round(.8*end,4),round(end,4)]):
    for f in (250,500,1000):
     a,b=[Z(f'{t}_{m}{s}',window,f) for t in names]
     x,y=[v.imag/(2*np.pi*f*.001) for v in [a,b]]
     w.writerow([m,4 if s else 15,window,f,*np.round([x,y,y-x,a.real,b.real],6)])
     if f==500:print(m,s,window,x,y,y-x)
     if s and m=='0.075' and f==500:delta=y-x
# Use only the difference. Avoid adding the common test fixture to the board model.
model=Path('../ac.py').read_text().split('with tempfile.TemporaryDirectory()')[0]
assert 'Lb b b1 1.2n' in model
exec(model.replace('lpk,eff,esr):','lpk,eff,esr,L):').replace('Lb b b1 1.2n','Lb b b1 {L}n'))
with tempfile.TemporaryDirectory() as td,open('sensitivity.csv','w',newline='') as out:
 w=csv.writer(out);w.writerow('nH_mm,eff,ESR_mohm,vias,L_nH,peak_kHz,peak_mohm_10k_10M,Z100k_mohm,Z1M_mohm,Z10M_mohm'.split(','))
 for l in (.15,.3,.6):
  for e in (.4,.7,1):
   for esr in (5,15):
    for label,L in [('one',1.2),('pair',1.2+delta)]:
     assert L>0
     w.writerow([l,e,esr,label,round(L,6),*run(td,46.665,7.41,l,e,esr,L)])
