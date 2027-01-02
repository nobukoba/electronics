import numpy as np,subprocess,csv,tempfile,os
from pathlib import Path
# Passive network after input protection. Compare identical rail ramps, capacitive inrush only.
def run(m,c,rise):
 l=['M62'+m,'Vsrc sw 0 DC 5 AC 1 PWL(0 0 %gu 5)'%rise]
 for ref,a,b,r in [(10,'sw','pf',2.4),(50,'pf','usb',2.4),(6,'usb','cmp',15),(7,'usb','amp',1),(5,'sw','nf',2.4),(9,'nf','pump',2.4)]:
  l.extend([f'R{ref} {a} x{ref} {r}',f'L{ref} x{ref} {b} 1n'])
 caps={80:'pf',81:'nf',1:'pump',8:'usb',5:'cmp',82:'cmp',6:'amp',83:'amp'}
 if m=='T':caps.update({85:'pf',86:'nf'})
 for i in range(1,5):caps[i*10+1]='cmp';caps[i*10+3]='amp'
 for n,node in caps.items():
  val=.1 if n in [11,21,31,41,13,23,33,43] else c
  l.extend([f'Rc{n} {node} y{n} .015',f'Lc{n} y{n} z{n} .8n',f'C{n} z{n} 0 {val}u'])
 l+=['.control','set wr_singlescale','ac dec 100 10 100meg','wrdata ac.txt vdb(cmp) vdb(amp) vdb(pump)','tran 0.5u 15m','wrdata tr.txt i(Vsrc) v(cmp) v(amp) v(pump)','quit','.endc','.end']
 with tempfile.TemporaryDirectory() as d:
  Path(d,'model.cir').write_text('\n'.join(l)+'\n')
  res=subprocess.run(['ngspice','-b','model.cir'],cwd=d,capture_output=True,check=True)
  ac=np.loadtxt(Path(d,'ac.txt'));tr=np.loadtxt(Path(d,'tr.txt'))
  assert tr[-1,0]>=.01499 and len(ac)==701
  return [m,c,rise,round(-tr[:,1].min()*1000,2),round(tr[:,2:].max(),5),*np.round(ac[:,1:].max(axis=0),4),*np.round(ac[[200,300,400],1:].flatten(),3)]
with open('filter.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('version effective_uF ramp_us peak_charge_mA max_V max_cmp_db max_amp_db max_pump_db cmp_1k amp_1k pump_1k cmp_10k amp_10k pump_10k cmp_100k amp_100k pump_100k'.split())
 for c in [3,10]:
  for rise in [500,2000,5000,10000]:
   for m in ['S','T']:w.writerow(run(m,c,rise))
