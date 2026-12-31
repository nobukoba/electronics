"""M62H and M62J, per active source. 100 mVpp input or 10 mApp injected load. Lumped linear equivalent, negative rail magnitude."""
import csv,sys,os
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(os.getenv('REV',Path(__file__).resolve().parents[2]))/'spice/receiver'))
from ng import run
def analyze(new,k,load,r,l,esl):
 lines=['Vsrc s 0 AC '+('0' if load else '1'), 'Rsrc s a '+str(r),'Lc a port '+str(l)+'u','Cd d 0 '+str(k)+'u','Rd port d 15','Rin port on 0.0283','Lpkg on sw 1n','Cp port 0 100n','Rcmp usb cmp 1','Ramp usb amp 1','Rneg raw neg 1','Rpump pump raw 2.5','R3 cmp ref 20k','R4 ref 0 10k','Cref ref 0 14n']
 nodes=['usb','pump','cmp','amp','raw','neg']
 if True:
  lines+=['R10 sw pf 2.4','R50 pf usb 2.4','R5 sw nf 2.4','R9 nf pump 2.4']
  nodes+=['pf','nf']

 for n in nodes:
  lines.extend([f'R{n}e {n} {n}e .035',f'L{n}e {n}e {n}c {esl}n',f'C{n}b {n}c 0 {10*k}u'])
 if new:
  for n in ['cmp','amp','neg']:lines.extend([f'R{n}x {n} {n}x .035',f'L{n}x {n}x {n}y {esl}n',f'C{n}x {n}y 0 {10*k}u'])
 for n in ['cmp','amp','neg']:lines+=[f'Rd{n} {n} {n}d .01',f'Ld{n} {n}d {n}f .25n',f'Cd{n} {n}f 0 .4u']
 if load=='step':
  lines[0]='Vsrc s 0 5'
  lines+=['Ic cmp 0 PWL(0 .01975 10u .01975 10.01u .035)','Ia amp 0 .056','In neg 0 PWL(0 .056 10u .056 10.01u .145)']
  t,*v=run('\n'.join(lines),'tran .05u 511u 0 .05u','time cmp amp neg ref')
  assert t[-1]>=510e-6
  return [[us]+[(a[0]-np.interp((10+us)*1e-6,t,a))*1000 for a in v] for us in [1,10,100,500]]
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
      a=['M62J' if new else 'M62H','pump10mA' if load else 'source100mV',k,r,l,esl]
      f,v=analyze(new,k,load,r,l,esl)
      v*=10 if load else 100
      for i in [100,200,300,400,500,530,600]:w.writerow(a+[round(f[i],3),*v[:,i]])
      p.writerow(a+[max(v[2]),f[np.argmax(v[2])],*[max(v[i,400:]) for i in (2,5,6)]])

with open('step.csv','w',newline='') as h:
 w=csv.writer(h,lineterminator='\n')
 w.writerow('rev k us cmp_drop_mV amp_drop_mV neg_magnitude_drop_mV ref_drop_mV'.split())
 for new in [False,True]:
  for k in [.25,.5,1,1.2]:
   for row in analyze(new,k,'step',.2,.5,.6):w.writerow(['M62J' if new else 'M62H',k]+row)
