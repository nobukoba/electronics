"""M62J supply screening only. Needs KiCad 10 ngspice.dll, NumPy, and rev-m/spice/receiver/ng.py."""
import csv,os,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(os.getenv('REV',Path(__file__).resolve().parents[2]))/'spice/receiver'))
from ng import run
def test(v1,v2,drop,scale,dt,slope):
 # Magnitudes only for the charge pump. variable V/ms, 28.3 mOhm, 0.5 A typical idealized limiter.
 lines=['.options method=gear reltol=.0002', 'Cbus sw 0 500p','Rleak sw 0 100k']
 for j,v in enumerate([v1,v2],1):
  event=f' 16m {v} 16.01m 0' if drop==j else ''
  lines.extend([f'Vs{j} src{j} 0 PWL(0 0 10u {v}{event})',f'Rsrc{j} src{j} a{j} .2',f'L{j} a{j} b{j} .5u',f'Cin{j} b{j} 0 100n',f'Rd{j} b{j} d{j} 15',f'Cd{j} d{j} 0 {scale}u',f'Rdiv{j} b{j} 0 35.07k',f'Vg{j} g{j} 0 PWL(0 0 1.5m 0 {1.5+6/slope}m 6)',f'Vsen{j} b{j} p{j} 0',f'B{j} p{j} sw I=min(.5,max(0,(min(v(g{j}),v(p{j}))-v(sw))/.0283))'])
 lines+=['R10 sw pf 2.4','R50 pf usb 2.4','R5 sw nf 2.4','R9 nf pump 2.4','Rc usb cmp 1','Ra usb amp 1','R8 raw neg 1',
 'Bc cmp 0 I=.035*min(1,max(0,(v(cmp)-1.5)/1.5))','Ba amp 0 I=.056*min(1,max(0,(v(amp)-1.5)/1.5))',
 'Bn neg 0 I=.145*min(1,max(0,(v(neg)-1.4)/1.5))','Bp pump raw I=min(.2,max(0,(v(pump)-v(raw))/2.5))*min(1,max(0,(v(pump)-2.5)/.2))',
 'R3 cmp ref 20k','R4 ref 0 10k','Cr ref 0 14n']
 for node in ['pf','nf','usb','pump','cmp','amp','raw','neg']:
  lines.append(f'C{node} {node} 0 {(20 if node in ('cmp','amp','neg') else 10)*scale+(.4 if node in ["cmp","amp","neg"] else 0)}u')
 t,sw,i,j,c,a,n,r,u,v=run('\n'.join(lines),f'tran {dt}u 17m 0 {dt}u','time sw vsen1#branch vsen2#branch cmp amp neg ref vs1#branch vs2#branch')
 assert t[-1]>=.016999
 return [v1,v2,drop,scale,dt]+[round(x,6) for x in [max(-min(u),-min(v)),max(max(i),max(j)),min(sw[t>=.01595]),max(sw),c[-1],a[-1],-n[-1],r[-1]]]+[slope]
with open('supply.csv','w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('USB_V DC_V remove scale dt_us source_peak_A branch_peak_A min_sw_after15950us_V max_sw_V cmp_end_V amp_end_V neg_end_V ref_end_V slope_V_ms'.split())
 for x in [(5,0,0),(0,5,0),(5,5,0),(5.15,4.85,1),(4.85,5.15,2),(4.75,0,0),(0,5.25,0)]:
  for scale in [.25,.4,1,1.2]:
   for slope in [.55,.85]:
    for dt in [1,.5]:w.writerow(test(*x,scale,dt,slope))

