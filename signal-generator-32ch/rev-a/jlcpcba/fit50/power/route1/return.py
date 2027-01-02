from pathlib import Path
import numpy as np,sys,tempfile,subprocess,csv
names=[f'{case}_{grid}' for grid in ['0.08','0.05'] for case in ('old','new')]
if '--capture' in sys.argv:
 d={}
 for n in names:
  folder=Path('work',n)
  log=(folder/'solver.log').read_text()
  print(n,log.splitlines()[-3],log.count('Unused primitive'))
  d[n]=np.stack([np.loadtxt(folder/f'port_{a}t_1',comments='%').T for a in 'ui'])
 np.savez_compressed('ports.npz',**d)
ports=np.load('ports.npz')
end=min(ports[n][0,0,-1] for n in names)
def L(port,tmax):
 def fft(t,y):
  return np.exp(-2j*np.pi*500e6*t)@(y*(.5+.5*np.cos(np.pi*np.clip((t/tmax-.8)*5,0,1))))
 v,i=[fft(t,y) for t,y in port]
 return (v/i).imag/np.pi
with open('return.csv','w',newline='') as f,tempfile.TemporaryDirectory() as td:
 w=csv.writer(f);w.writerow(['case','ns','L_nH','peak_mV_10mA_1ns'])
 for n in names:
  for t in [.8*end,end]:
   l=L(ports[n],t)
   assert l>0
   Path(td,'g.cir').write_text(f"""GND return sensitivity
I1 0 x PULSE(0 10m 1n 1n 1n 4n 20n)
L1 x 0 {l}n
.control
tran 5p 3n
wrdata v.dat v(x)
quit
.endc
.end
""")
   subprocess.run(['ngspice_con','-b','g.cir'],cwd=td,stdout=subprocess.DEVNULL,check=True)
   peak=np.loadtxt(Path(td,'v.dat'))[:,1].max()*1000
   row=[n,t*1e9,l,peak];w.writerow(row);print(row)
