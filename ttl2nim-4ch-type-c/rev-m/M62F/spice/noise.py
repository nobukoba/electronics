"""M62 and M62F, per active source. 100 mVpp input or 10 mApp injected load. Lumped linear equivalent, negative rail magnitude."""
import csv,sys,os
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(os.getenv('REV',Path(__file__).resolve().parents[2]))/'spice/receiver'))
from ng import run
def analyze(new,k,load,r,l,esl):
 lines=['Vsrc s 0 AC '+('0' if load else '1'), 'Rsrc s a '+str(r),'Lc a port '+str(l)+'u','Cd d 0 '+str(k)+'u','Rd port d 15','Rin port on 0.0283','Lpkg on sw 1n','Cp port 0 100n','Rcmp usb cmp 1','Ramp usb amp 1','Rneg raw neg 1','Rpump pump raw 2.5','R3 cmp ref 20k','R4 ref 0 10k','Cref ref 0 14n']
 nodes=['usb','pump','cmp','amp','raw','neg']
 if new:
  lines+=['R10 sw pf 2.4','R50 pf usb 2.4','R5 sw nf 2.4','R9 nf pump 2.4']
  nodes+=['pf','nf']
 else:lines+=['R10 sw usb 5','R5 sw pump 5']
 for n in nodes:
  lines.extend([f'R{n}e {n} {n}e .035',f'L{n}e {n}e {n}c {esl}n',f'C{n}b {n}c 0 {10*k}u'])
 for n in ['cmp','amp','neg']:lines+=[f'Rd{n} {n} {n}d .01',f'Ld{n} {n}d {n}f .25n',f'Cd{n} {n}f 0 .4u']
 if load:lines+=['Iload pump 0 AC 1']
 f,*v=run('\n'.join(lines),'ac dec 100 10 10Meg','frequency port sw cmp amp ref pump neg')
 assert len(f)==601 and np.isfinite(v).all()
 return f.real,np.abs(v)
with open('noise.csv','w',newline='') as g,open('peaks.csv','w',newline='') as h:
 w=csv.writer(g,lineterminator='\n');p=csv.writer(h,lineterminator='\n')
 header='rev input bulk_factor Rsource Lsource_uH ESL_nH'.split()
 w.writerow(header+' Hz port_mVpp sw_mVpp cmp_mVpp amp_mVpp ref_mVpp pump_mVpp neg_mVpp'.split())
 p.writerow(header+' cmp_peak_mVpp cmp_peak_Hz cmp_above100k_mVpp pump_above100k_mVpp neg_above100k_mVpp'.split())
 for new in [False,True]:
  for load in [False,True]:
   for k in [.25,.4,.5,1,1.2]:
    for r,l in [(1e-5,1e-6),(.2,.5),(.1,1),(.4,.2)]:
     for esl in [.6,2]:
      a=['M62F' if new else 'M62','pump10mA' if load else 'source100mV',k,r,l,esl]
      f,v=analyze(new,k,load,r,l,esl)
      v*=10 if load else 100
      for i in [100,200,300,400,500,530,600]:w.writerow(a+[round(f[i],3),*v[:,i]])
      p.writerow(a+[max(v[2]),f[np.argmax(v[2])],*[max(v[i,400:]) for i in (2,5,6)]])
