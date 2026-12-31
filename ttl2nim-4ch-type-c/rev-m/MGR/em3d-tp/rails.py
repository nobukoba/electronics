"""MGR small-signal rail checks. Run with the dependencies used by MGP/spice."""
import os,sys,csv
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
rev=Path(os.environ['REV_M']).resolve() if 'REV_M' in os.environ else here.parents[1]
sys.path.insert(0,str(rev/'MGP/spice'))
from power import circuit,run
field={float(r['width_mm']):[float(r[t]) for t in ['C_pF_mm','L_nH_mm']] for r in csv.DictReader(open(rev/'spice/receiver/field.csv')) if r['h_mm']=='0.21' and r['refine']=='1' and not r['gap_mm']}
cp,lp=np.mean([field[.25],field[.35]],axis=0)
nodes={'VSW':'sw','VUSB':'usb','VCMP':'cmp','VREF':'ref','VAMP':'amp','VNEG':'neg'}
def stubs(add):
    for row in csv.DictReader(open('pads.csv')):
        name,net,*rest=row.values()
        if net=='GND':continue
        x,y,u,v,d,w=map(float,rest)
        assert w==.3
        length=np.hypot(u-x,v-y)
        c=np.pi*d*d/4*8.8541878e-3*4.4/.21+max(0,length-d/2)*cp
        yield f'L{name} {nodes[net]} {name} {lp*length}n'
        yield f'C{name} {name} 0 {c+add}p'
with (here/'ripple.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('pad_setting stimulus bulk_scale D1_dynamic_ohm Hz VCMP_mVpp VAMP_mVpp VREF_mVpp VPUMP_mVpp'.split())
 for src in ['port','pump']:
  for scale in [1,.5]:
   for rd in [.1,.25]:
    lines,p=circuit('MGP',scale,ac=True)
    lines=[x.replace('sw pump .5','sw pump 5').replace('sw usb .5','sw usb 5') for x in lines]
    lines+=[f'Rd port vin {rd}','Ctvs port 0 12p','Vraw raw 0 0','R3 cmp ref 20k','R4 ref 0 10k','Cref ref 0 5n']
    lines+=['Vport port 0 ac 1'] if src=='port' else ['Rcable 0 cab .2','Lcable cab port .5u','Ip pump 0 ac 1']
    for setting,extra in [('old',[]),('tp',list(stubs(0))),('all10p',list(stubs(10)))]:
     freq,*v=run('\n'.join(lines+extra),'ac dec 100 10 10Meg','frequency cmp amp ref pump')
     assert len(freq)==601 and np.isfinite(v).all()
     for hz in [100,1000,10000,100000,1000000,2000000,5000000]:
      w.writerow([setting,src,scale,rd,hz,*[f'{100*np.interp(hz,freq.real,abs(x)):.7g}' for x in v]])
