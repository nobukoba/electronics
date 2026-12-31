"""MGR small-signal rail checks. Run with the dependencies used by MGP/spice."""
import os,sys,csv
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
rev=Path(os.environ['REV_M']).resolve() if 'REV_M' in os.environ else here.parents[1]
sys.path.insert(0,str(rev/'MGP/spice'))
from power import circuit,run
with (here/'ripple.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('stimulus bulk_scale D1_dynamic_ohm Hz VCMP_mVpp VAMP_mVpp VREF_mVpp VPUMP_mVpp'.split())
 for src in ['port','pump']:
  for scale in [1,.5]:
   for rd in [.1,.25]:
    lines,p=circuit('MGP',scale,ac=True)
    lines=[x.replace('sw pump .5','sw pump 5').replace('sw usb .5','sw usb 5') for x in lines]
    lines+=[f'Rd port vin {rd}','Ctvs port 0 12p','Vraw raw 0 0','R3 cmp ref 20k','R4 ref 0 10k','Cref ref 0 5n']
    lines+=['Vport port 0 ac 1'] if src=='port' else ['Rcable 0 cab .2','Lcable cab port .5u','Ip pump 0 ac 1']
    freq,*v=run('\n'.join(lines),'ac dec 100 10 10Meg','frequency cmp amp ref pump')
    assert len(freq)==601 and np.isfinite(v).all()
    for hz in [100,1000,10000,100000,1000000,2000000,5000000]:
     w.writerow([src,scale,rd,hz,*[f'{100*np.interp(hz,freq.real,abs(x)):.7g}' for x in v]])
