"""C62 placement sensitivity. Illustrative passive 2V5 model, no regulator loop."""
import subprocess,tempfile,csv
from pathlib import Path
def run(folder,feed,branch,lpk,eff,esr):
 # lumped trace model incl. assumed return path
 s=f"""C62 plane routing sensitivity
Itest 0 load AC 1
Rsrc src 0 30m
Rout src co 8m
Lout co co1 1n
Cout co1 0 {22*eff}u
Rf src f {feed*.65}m
Lf f bulk {feed*lpk}n
Rb bulk b {esr}m
Lb b b1 1.2n
Cb b1 0 {47*eff}u
Rt bulk t {branch*.65}m
Lt t load {branch*lpk}n
Rlocal load c 6m
Llocal c c1 0.45n
Clocal c1 0 {5.64*eff}u
.control
set noaskquit
ac dec 100 1k 100meg
wrdata z.dat mag(v(load))
quit
.endc
.end
"""
 p=Path(folder)
 (p/'pdn.cir').write_text(s)
 subprocess.run(['ngspice','-b','-o','sim.log','pdn.cir'],cwd=p,check=True,timeout=10,stdout=subprocess.DEVNULL)
 z=[tuple(map(float,l.split())) for l in (p/'z.dat').read_text().splitlines()]
 assert len(z)==501
 f,m=max((v for v in z if 1e4<=v[0]<=1e7),key=lambda v:v[1])
 return [round(x,4) for x in (f/1e3,m*1000,z[200][1]*1000,z[300][1]*1000,z[400][1]*1000)]
with tempfile.TemporaryDirectory() as td,open('ac.csv','w',newline='') as out:
 w=csv.writer(out);w.writerow('nH_mm,eff,ESR_mohm,case,peak_kHz,peak_mohm_10k_10M,Z100k_mohm,Z1M_mohm,Z10M_mohm'.split(','))
 for l in (.15,.3,.6):
  for e in (.4,.7,1):
   for esr in (5,15):
    for label,a,b in [('Q30',20.279,42.78),('local',46.665,7.41)]:
     w.writerow([l,e,esr,label,*run(td,a,b,l,e,esr)])
