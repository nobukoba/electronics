"""Fit passive constant-resistance bridged-T loss sections to Belden 8216.
https://catalog.belden.com/techdatam/8216.pdf, p. 2. Frequency in MHz."""
from pathlib import Path
import json,csv
import numpy as np

here=Path(__file__).resolve().parent
freq=np.array([1,10,50,100,200,400,700,900,1000])
target=np.array([6.2339,10.8273,19.0298,27.5604,41.0125,62.339,88.587,101.711,111.554])/100
dcr=(318.257+35.1067)/1000
# Two series 50 ohm arms. Bridge R||L, shunt 2500/R + 1/(s*C).
def fit(length):
 from scipy.optimize import least_squares
 def model(v):
  r,p=v[:4],v[4:]
  z=r*(1j*freq[:,None])/(p+1j*freq[:,None])
  return 20*np.log10(1+dcr*length/100)+20*np.log10(abs(1+z/50)).sum(axis=1)
 res=least_squares(lambda v:model(v)-target*length,[.25,.45,1,5,1,30,250,1500],bounds=(.001,2e4),max_nfev=8000)
 assert res.success
 rows=[]
 for r,p in zip(res.x[:4],res.x[4:]):
  l=r/(2*np.pi*p*1e6)
  rows.append([r,l,2500/r,l/2500])
 return dict(length_m=length,dcr=dcr*length,td_ns=5.05274*length,stages=rows),model(res.x)
def net(spec):
 lines=['.subckt coax left right',f"Rdc left a0 {spec['dcr']}"]
 for j,(r,l,g,c) in enumerate(spec['stages']):
  a,b,m=f'a{j}',f'a{j+1}',f'm{j}'
  lines.extend([f'Ra{j} {a} {m} 50',f'Rb{j} {m} {b} 50',f'Rx{j} {a} {b} {r}',f'Lx{j} {a} {b} {l}',f'Rg{j} {m} g{j} {g}',f'Cg{j} g{j} 0 {c}'])
 return '\n'.join(lines+[f"Oprop a4 0 right 0 modelcoax\n.model modelcoax LTRA(R=0 L=252.637n C=101.0548p G=0 LEN={spec['length_m']} LININTERP)",'.ends coax'])
if __name__=='__main__':
 specs={}
 with (here/'coax_fit.csv').open('w',newline='') as out:
  w=csv.writer(out);w.writerow(['m','MHz','target_dB','model_dB','error_dB'])
  for length in [.25,1.,2.]:
   spec,att=fit(length)
   specs[str(length)]=spec
   print(length,max(abs(att-target*length)),spec['stages'][0])
   for row in zip(freq,target*length,att,att-target*length):w.writerow([length,*row])
 (here/'coax.json').write_text(json.dumps(specs,indent=2))
