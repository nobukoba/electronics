"""5 V removal into a 20 ohm load. Two limiting switch assumptions."""
from pathlib import Path
import subprocess,numpy as np,csv,tempfile
with open('off.csv','w',newline='') as out,tempfile.TemporaryDirectory() as tmp:
 w=csv.writer(out);w.writerow('revision mode k fall_us raw_min raw_max out_min out_max reverse_A out_0p5V_ms'.split())
 for new in (0,1):
  for mode in ('open','closed'):
   for k in (.25,1):
    for fall in (.1,100):
     deck=f"""Input collapse
V1 s 0 PWL(0 5 10u 5 {10+fall}u 0)
Rs s x .05
Lc x raw 700n
C71 raw 0 {k}u
Rsw raw soft {1e9 if mode=='open' else .079}
C77 soft 0 {10*k}u ic=5
R4 soft m .016
L4 m o 1u ic=.25
R36 o d {.47 if new else .22}
C72 d 0 {44*k}u ic=4.996
Cout o 0 {52*k}u ic=4.996
Rload o 0 20
{('R38 raw dam 1' + chr(10) + 'C78 dam 0 '+str(k*10)+'u ic=5') if new else ''}
.ic v(raw)=5 v(soft)=5 v(o)=4.996 v(d)=4.996
.control
set wr_singlescale
tran .2u 6m
wrdata off.txt v(raw) v(o) i(Lc)
quit
.endc
.end
"""
     Path(tmp,'off.cir').write_text(deck)
     subprocess.run(['ngspice_con','-b','-o','off.log','off.cir'],cwd=tmp,check=True,stdout=subprocess.DEVNULL)
     t,a,b,i=np.loadtxt(Path(tmp,'off.txt')).T
     assert t[-1]>.00599
     w.writerow([8+new,mode,k,fall,*np.round([min(a),max(a),min(b),max(b),-min(i),(t[np.where(b>.5)[0][-1]]-10e-6)*1000],4)])
