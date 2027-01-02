from pathlib import Path
import csv,hashlib,json,zipfile
for name in ['sg32.kicad_pcb','SG32-ROUTE8B-QUOTE.zip','BOM-without-J1.csv','CPL-FIT50.csv']:
 print(name, hashlib.sha256(Path('..',name).read_bytes()).hexdigest())
assert json.load(open('sg32.json'))==json.load(open('fresh.json'))
print('KiCad re-export matches simulation input')
q='SG32-ROUTE8B-QUOTE.zip'
for name in ['audit','u1']:
 src=Path('..',name+'.py').read_text().replace('SG32-FIT50-ROUTE8B-DFM-ONLY.zip','../'+q)
 exec(src,{})
def rows(p):
 return {(r['case'],r['gap_ns'],r['ch']):r for r in csv.DictReader(open(p))}
a,b=map(rows,['waves.csv','halfstep.csv'])
assert len(a)==128 and a.keys()==b.keys()
with open('timesteps.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['case','gap_ns','changed_split','min_valid_low_ns_fine','max_abs_delta_ps_paired'])
 for c,g in sorted({k[:2] for k in a}):
  keys=[k for k in a if k[:2]==(c,g)]
  valid=[k for k in keys if a[k]['split']==b[k]['split']=='1']
  def low(t,k):return float(t[k]['low_m100_ns'])
  row=[c,g,sum(a[k]['split']!=b[k]['split'] for k in keys),min(low(b,k) for k in valid),round(max(abs(low(a,k)-low(b,k)) for k in valid)*1000,4)]
  print(*row)
  w.writerow(row)
