"""Check complete pairs, compare slopes and threshold timing, write an auditable table."""
from pathlib import Path
import csv,math
d=Path(__file__).resolve().parent
def load(file):
 with (d/file).open() as f:return list(csv.DictReader(f))
r=load('edges.csv')
assert len(r)==171 and all(t['status'].startswith('complete') for t in r)
for t in r:
 assert all(float(t[k])==2 for k in ['hits200','hits400','hits600'])
 assert all(0<float(t[k])<1 for k in ['leading_ns','trailing_ns'])
def index(case,step):
 return {tuple(list(t.values())[:8]):t for t in r if t['case']==case and (('5' if 'retry' in t['status'] else t['step_ps'])==step)}
old=index('MGQ','5')
assert len(old)==54
with (d/'comparison.csv').open('w',newline='') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('case quantity min_ns max_ns min_change_ps max_change_ps max_refinement_ps'.split())
 for case in ('MGQ','MGR','stress'):
  a=index(case,'5')
  fine=index(case,'2.5')
  assert old.keys()==a.keys() and len(fine)==3
  for name in ('leading_ns','trailing_ns','arrival_ns','width400_ns'):
   values=[float(x[name]) for x in a.values()]
   delta=[1000*(float(a[k][name])-float(old[k][name])) for k in old]
   err=max(1000*abs(float(a[k][name])-float(fine[k][name])) for k in fine)
   out.writerow([case,name,min(values),max(values),round(min(delta),4),round(max(delta),4),round(err,4)])
p=load('vbus.csv')
assert len(p)==97 and all(t['result']=='complete' for t in p)
assert max(float(t['vinMax']) for t in p)<5.5
assert max(float(t['switchAmax']) for t in p)<2
print('171 signal and 97 supply simulations complete. Paired comparison OK.')
