"""Updated input filter comparison. Uses ngspice CLI, no vendor control loop."""
import numpy as np, csv,subprocess,tempfile
from pathlib import Path
def run(td,c77,k=.5,l=1,rs=.1,lc=300,v=5,ramp=1,rise=864,ron=.079):
 def cap(i,node,c,r=.015,h=.8):
  return f'Rc{i} {node} a{i} {r}\nLc{i} a{i} b{i} {h}n\nCc{i} b{i} 0 {c*k}u\n'
 # Cold-start envelope from SG32 startup.py. AC uses closed-switch R_on only.
 passive=cap(71,'raw',1)+f'R4 soft m .016\nL4 m o {l}u\nCp m o 4p\nR36 o damp .22\n'
 for i in (72,76):passive+=cap(i,'damp',22,.012,1.3)
 passive+=cap(75,'o',22,.012,1.3)
 for i in (8,10,12):passive+=cap(i,'o',10)
 if c77:passive+=cap(77,'soft',c77,.015,1.5)
 deck=f"""SG32 damped input
V1 src 0 dc {v} ac 1 PWL(0 0 {ramp}u {v})
Rs src line {rs}
Lc line raw {lc}n
R37 raw en 10k
C74 en 0 1u
Bct 0 ctl I=(v(en)>1.23 && v(ctl)<7) ? {4/rise} : 0
Cint ctl 0 1u
Rint ctl 0 1G
Bsw x 0 V=min(v(ctl),v(raw))
Vmon x y 0
Ron y soft {ron}
Fload raw 0 Vmon 1
{passive}
Iload o 0 dc 0 ac 0 PWL(0 0 7m 0 7.05m .25 7.4m .25 7.401m 1 7.7m 1 7.701m .25)
.control
set wr_singlescale
tran .2u 8m
wrdata tr.txt v(raw) v(soft) v(o) i(Vmon) v(damp)
quit
.endc
.end
"""
 ac=deck.split('Bct')[0]+f'Ron raw soft {ron}\n'+passive+"""Rload o 0 5
Itest o 0 dc 0 ac 0
.control
set wr_singlescale
ac dec 200 100 30Meg
wrdata ac.txt db(v(o))
alter @v1[acmag] = 0
alter @itest[acmag] = 1
ac dec 200 100 30Meg
wrdata back.txt db(i(v1))
quit
.endc
.end
"""
 for name,net in [('tran',deck),('ac',ac)]:
  (td/(name+'.cir')).write_text(net)
  subprocess.run(['ngspice_con','-b','-o',name+'.log',name+'.cir'],cwd=td,stdout=subprocess.DEVNULL,check=True,timeout=25)
 t,raw,soft,o,i,damp=np.loadtxt(td/'tr.txt').T
 f,g=np.loadtxt(td/'ac.txt').T
 _,h=np.loadtxt(td/'back.txt').T
 assert t[-1]>.007999 and o[t<.007][-1]>v-.01 and np.isfinite(h).all()
 start=t<.007
 return [c77,k,l,rs,lc,v,ramp,rise,ron,*np.round([max(g),f[g.argmax()],*np.interp([1e5,1.5e6,3e6,6e6],f,g),np.interp(1.5e6,f,h),max(raw),max(soft[start]),max(o[start]),max(i[start]),min(o[t>.0074]),max(o[t>.0074]),max((o-damp)**2/.22)],5)]
with open('sweep.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow('C77_uF k L_uH Rs cable_nH V ramp_us Tr_us Ron pk_dB pk_Hz dB100k dB1M5 dB3M dB6M back1M5 rawMax softMax startMax startA stepMin stepMax R36pkW'.split())
 for args in [(),(.25,.7,.05,700,5.25,.1,432,.065),(1,1.3,.2,100,4.75,1000,1296,.115),(.25,1.3,.05,100,5.25,1,864,.079),(1,.7,.05,700,5.25,1,432,.065)]:
  for c in [0,4.7,10,22]:
   with tempfile.TemporaryDirectory() as td:row=run(Path(td),c,*args)
   w.writerow(row);fp.flush()
