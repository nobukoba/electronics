"""Check only input surge before U11 enables. Run in route9."""
import subprocess,tempfile,csv,numpy as np
from pathlib import Path
with tempfile.TemporaryDirectory() as d,open('surge.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow('R38 k Rs L_nH V ramp_us peakV peakA peakW'.split())
 for r in (.82,1,1.2,1.5,2.2,3.3):
  vals=[]
  for k,rs,l,v,t in [(.5,.1,300,5,1),(.25,.05,700,5.25,.1),(.25,.05,100,5.25,1),(1,.05,700,5.25,1)]:
   deck=f"""RAW5 before U11
V1 src 0 PWL(0 0 {t}u {v})
Rs src line {rs}
Lc line raw {l}n
R37 raw en 10k
C74 en 0 1u
R71 raw a .015
L71 a b .8n
C71 b 0 {k}u
R38 raw dam {r}
R78 dam c .015
L78 c e .8n
C78 e 0 {10*k}u
.control
set wr_singlescale
tran 2n 60u
wrdata raw.txt v(raw) i(Lc) v(dam)
quit
.endc
.end
"""
   Path(d,'raw.cir').write_text(deck)
   subprocess.run(['ngspice_con','-b','-o','raw.log','raw.cir'],cwd=d,stdout=subprocess.DEVNULL,check=True)
   ts,a,i,b=np.loadtxt(Path(d,'raw.txt')).T
   assert ts[-1]>=59.99e-6
   vals.append([max(a),max(i),max((a-b)**2/r)])
   w.writerow([r,k,rs,l,v,t,*np.round(vals[-1],4)])
  print(r,np.round(np.max(vals,axis=0),3))
