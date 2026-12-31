import os
from pathlib import Path
import csv,numpy as np
from collections import defaultdict
def extract():
 rows=defaultdict(list)
 for n,kind,*v in list(csv.reader(open('geometry.csv')))[1:]:
  rows[n].append((kind,*map(float,v)))
 field={float(r['width_mm']):[float(r[t]) for t in ['C_pF_mm','L_nH_mm']] for r in csv.DictReader(open(str(Path(os.environ['REV'])/'spice/receiver/field.csv'))) if r['h_mm']=='0.21' and r['refine']=='1' and not r['gap_mm']}
 totals={}
 for n,items in sorted(rows.items()):
  pads=[t for t in items if t[0]!='line']
  length=clear=cap=ind=0
  for kind,x,y,w,h,a,b in items:
   if kind!='line':continue
   d=np.hypot(x-a,y-b)
   t=(np.arange(1000)+.5)/1000
   valid=np.ones(1000,bool)
   for _,u,v,s,r,*z in pads:
    valid &= (abs(x+(a-x)*t-u)>s/2)|(abs(y+(b-y)*t-v)>r/2)
   length+=d
   clear+=d*valid.mean()
   cap+=d*valid.mean()*field[w][0]
   ind+=d*field[w][1]
  # Rectangular SMD plates. PTH via and barrel discontinuities added separately.
  plate=sum(s*r for kind,u,v,s,r,*z in pads if kind=='pad')*8.8541878e-3*4.4/.21
  totals[n]=[length,clear,cap,plate,cap+plate,ind]
 assert len(totals)==24
 for n,v in totals.items():assert np.allclose(v,totals[n[:-1]+'1'],atol=.003)
 return totals
if __name__=='__main__':
 with open('parasitics.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('net length_mm outside_pads_mm trace_pF pads_pF total_pF series_nH'.split())
  for n,v in extract().items():w.writerow([n,*np.round(v,5)])
