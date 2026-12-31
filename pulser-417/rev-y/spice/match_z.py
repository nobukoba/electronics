"""Frozen operating points. Remove cable, inject 1 A AC at SMA, reference vp."""
from match_check import *
from simulate import models,tempfile,shutil,subprocess
def impedance(label,net,state):
    s=net.split("Tcable")[0].replace('PULSE(2.5 0 10n 2n 2n 50u 100u)',str(state))
    s+="""
Iz vp jack DC 0 AC 1
.options temp=25
.control
op
print v(pin) v(base) v(outg)
ac dec 40 1Meg 3G
wrdata z.dat v(jack,vp)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for f in ('SN74LVC1G08.cir','SN74LVC1G132.cir'):shutil.copy(models/f,p)
        (p/'z.cir').write_text(s)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','z.log','z.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        print([x for x in (p/'z.log').read_text(errors='ignore').splitlines() if 'v(' in x][-4:])
        f,r,x=np.loadtxt(p/'z.dat').T
        reflection=abs((r+1j*x-50)/(r+1j*x+50))
        for i in range(len(f)):yield [label,state,f[i],r[i],x[i],reflection[i]]
if __name__=='__main__':
    with (out/'impedance.csv').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('version sense_V Hz real_ohm imag_ohm gamma_abs'.split())
        for name,n in [('Y1K',circuit),('Y1M',net(*selected))]:
            for state in [0,2.5]:w.writerows(impedance(name,n,state))
