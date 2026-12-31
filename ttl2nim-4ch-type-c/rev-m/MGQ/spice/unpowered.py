"""Unpowered input test. Pin protection is illustrative. Includes cable reflections."""
from pathlib import Path
import csv,sys
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'spice/receiver'))
from ng import run
with (here/'unpowered.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('rev series_min source_ohm m slew_ns endHigh_mA maxClamp_mA maxConnector_V'.split())
    for rev,r,cap in [('MGP',46.53,13),('MGQ',425.7,3)]:
        for rs in [40,50,55]:
            for length in [.25,1,2]:
                for slew in [.5,1.25]:
                    net=f"""Vs s 0 pulse(0 3.63 2n {slew}n {slew}n 70n 200n)
Rs s tx {rs}
T1 tx 0 rx 0 Z0=50 TD={5*length}n
Rp rx 0 10k
Cjack rx 0 2p
Rlim rx a {r}
Ltrace a pin 2n
Cpin pin 0 {cap}p
Dplus pin rail clamp
Dminus 0 pin clamp
Vcc rail 0 0
.model clamp D(Is=1n N=1.4 Rs=2)
.options method=gear reltol=.0001"""
                    t,i,u=run(net,'tran 5p 115n','time vcc#branch rx')
                    assert t[-1]>114.9e-9 and np.isfinite(i).all()
                    w.writerow([rev,r,rs,length,slew,round(float(np.interp(68e-9,t,i))*1e3,5),round(float(max(i))*1e3,5),round(float(max(u)),5)])
