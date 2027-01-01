"""Q14 cold start envelope, not a TI macro-model. Requires ngspice and numpy."""
import csv, subprocess, shutil, tempfile
from pathlib import Path
import numpy as np
exe=shutil.which("ngspice_con") or shutil.which("ngspice")
out=Path(__file__).resolve().parents[1]/"study/startup.csv"
def run(v=5,ramp=1,k=.5,l=1,r=.1,cable=300,rise=864,ron=.079,ven=1.23,ce=1):
    # Integrate a constant slope after the RC threshold, with bidirectional
    # R_on once fully enhanced. Sense current and reflect it to the adapter.
    deck=f"""SG32
V1 src 0 PWL(0 0 {ramp}u {v})
Rs src line {r}
Lc line raw {cable}n
R71 raw a 0.015
L71 a b .8n
C71 b 0 {(1 if rise else 10)*k}u
R37 raw en 10k
C74 en 0 {ce}u
Bct 0 ctl I=(v(en)>{ven} && v(ctl)<7) ? {4/rise if rise else 0} : 0
Cint ctl 0 1u
Rint ctl 0 1G
"""
    if rise:
        deck+=f"""Bsw x 0 V=min(v(ctl),v(raw))
Vmon x y 0
Ron y soft {ron}
Fload raw 0 Vmon 1
"""
    else:deck+="Vmon raw soft 0\n"
    deck+=f"""R4 soft m .016
L4 m o {l}u
Cp m o 4p
R36 o damp .22
R72 damp d .012
L72 d e 1.3n
C72 e 0 {22*k}u
Resr o u .005
Lesl u w .266667n
Cout w 0 {30*k}u
Iload o 0 PWL(0 0 7m 0 7.05m .25 7.4m .25 7.401m 1 7.7m 1 7.701m .25)
.control
set wr_singlescale
tran .2u 8m
wrdata tr.txt v(raw) v(en) v(o) i(V1) i(Vmon)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);(d/'in.cir').write_text(deck)
        subprocess.run([exe,'-b','in.cir'],cwd=d,stdout=subprocess.DEVNULL,check=True)
        t,raw,en,o,i,a=np.loadtxt(d/'tr.txt').T
    assert t[-1]>=.007999 and o[t<.007][-1]>v-.01
    start=t<.007
    return [v,ramp,k,l,r,cable,rise,ron,ven,ce,*np.round([1e3*t[np.argmax(en>=ven)],raw.max(),o[start].max(),-i[start].min(),a[start].max(),o.max(),o[t>.0074].min(),np.interp(.00765,t,o)],5)]
if __name__=='__main__':
    with out.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('V ramp_us Cfactor L_uH Rs cable_nH rise_us Ron VEN C74_uF enable_ms RAWmax EXT_start_max jack_A switch_A EXT_all_max step_min dc1A'.split())
        for row in [run(rise=0,ron=0),run(),run(ramp=1000)]:
            print(row);w.writerow(row)
        for v in (4.75,5.25):
            for ramp in (.1,1,1000):
                for k in (.25,1):
                    for l in (.7,1.3):
                        for r,c in [(.05,700),(.2,100)]:
                            for tr,ro,ve,cap in [(432,.065,1.13,.5),(1296,.115,1.30,1.1)]:
                                w.writerow(run(v,ramp,k,l,r,c,tr,ro,ve,cap))
