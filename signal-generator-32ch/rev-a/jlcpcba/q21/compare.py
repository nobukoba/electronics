"""5 V filter comparison. Python, numpy, ngspice 41. Based on design/startup.py."""
import csv,subprocess,shutil,tempfile
from pathlib import Path
import numpy as np
exe=shutil.which('ngspice_con') or shutil.which('ngspice')
def run(n,m,v=5,ramp=1,k=.5,l=1,r=.1,cable=300,rise=864,ron=.079,ven=1.23,ce=1):
    # Linearized fully on switch for AC. Transient uses the Q20 ramp approximation.
    common=f"""SG32
V1 src 0 dc {v} ac 1 PWL(0 0 {ramp}u {v})
Rs src line {r}
Lc line raw {cable}n
R71 raw a 0.015
L71 a b .8n
C71 b 0 {k}u
R37 raw en 10k
C74 en 0 {ce}u
"""
    network=f"""Ron y soft {ron}
R4 soft mid .016
L4 mid o {l}u
Cp mid o 4p
R36 o damp .22
R72 damp d .012
L72 d e 1.3n
C72 e 0 {22*k}u
Resr o u .005
Lesl u w .266667n
Cout w 0 {30*k}u
"""
    for i,node in enumerate(['o']*n+['damp']*m):
        network+=f'Ra{i} {node} p{i} .012\nLa{i} p{i} c{i} 1.3n\nCa{i} c{i} 0 {22*k}u\n'
    deck=common+f"""Bct 0 ctl I=(v(en)>{ven} && v(ctl)<7) ? {4/rise} : 0
Cint ctl 0 1u
Rint ctl 0 1G
Bsw x 0 V=min(v(ctl),v(raw))
Vmon x y 0
Fload raw 0 Vmon 1
"""+network+"""Iload o 0 PWL(0 0 7m 0 7.05m .25 7.4m .25 7.401m 1 7.7m 1 7.701m .25)
.control
set wr_singlescale
tran .2u 8m
wrdata tr.txt v(o) i(Vmon) v(damp) v(raw)
quit
.endc
.end
"""
    ac=common+'Vmon raw y 0\n'+network+"""Rload o 0 5
.control
set wr_singlescale
ac dec 150 100 10Meg
wrdata ac.txt db(v(o))
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        for name,data in [('ac',ac),('tr',deck)]:
            (Path(td)/(name+'.cir')).write_text(data)
            subprocess.run([exe,'-b',name+'.cir'],cwd=td,stdout=subprocess.DEVNULL,check=True)
        t,o,a,d,raw=np.loadtxt(Path(td)/'tr.txt').T
        f,g=np.loadtxt(Path(td)/'ac.txt').T
    assert t[-1]>=.007999 and o[t<.007][-1]>v-.01
    return [n,m,v,ramp,k,l,r,cable,rise,ron,ven,ce,*np.round([g.max(),f[g.argmax()],*np.interp([1e5,1e6,2.2e6],f,g),raw.max(),o[t<.007].max(),a[t<.007].max(),o.max(),o[t>.0074].min(),np.interp(.00765,t,o),abs(o-d).max()/.22],6)]
if __name__=='__main__':
    with open('comparison.csv','w',newline='') as h:
        w=csv.writer(h)
        w.writerow('direct damp V ramp_us Cfactor L_uH Rs cable_nH rise_us Ron VEN C74_uF peak_dB peak_Hz dB100k dB1M dB2M2 raw_V start_V start_A max_V min_V dc1A_V R36_peak_A'.split())
        for n,m in [(0,0),(1,0),(0,1),(1,1),(1,2)]:
            row=run(n,m);print(row,flush=True);w.writerow(row)
    from itertools import product
    with open('corners.csv','w',newline='') as h:
        w=csv.writer(h)
        w.writerow(open('comparison.csv').readline().strip().split(','))
        for v,k,l,(r,c),(tr,ro,ve,cap) in product((4.75,5.25),(.25,1),(.7,1.3),[(.05,700),(.2,100)],[(432,.065,1.13,.5),(1296,.115,1.30,1.1)]):
            for n in (0,1):
                w.writerow(run(n,n,v,.1,k,l,r,c,tr,ro,ve,cap))
            h.flush()
