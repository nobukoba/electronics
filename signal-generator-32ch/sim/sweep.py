from pathlib import Path
import numpy as np
from spice import run
import itertools,sys
# Times in ns, specified at half amplitude.
cases=list(itertools.product([1.0,2.0,3.0],[-.25,0,.25],[.75,1,1.25,1.5,1.75,2,2.25,2.5,3,4]))
period=40
if __name__=='__main__':
    dt=float(sys.argv[1]) if len(sys.argv)>1 else 10
    def pulse(b):
        pts=['0 0']
        for i,(r,skew,gap) in enumerate(cases):
            start=i*period+5+(10+gap+skew if b else 0)
            pts.extend(f'{start+t}n {v}' for t,v in [(-r/2,0),(r/2,3.3),(10-r/2,3.3),(10+r/2,0)])
        return 'PWL('+'\n+ '.join(pts)+')'
    run(f"""STM32G474 equivalent pad waveforms, TI OR, DS90LV031A input load
.include work/model.cir
.temp 25
vdd vcc 0 2.5
va a 0 {pulse(False)}
vb b 0 {pulse(True)}
x1 y a b vcc 0 SN74AUC1G32
cl y 0 5p
.tran {dt}p {period*len(cases)}n 0 {dt}p
.end
""")
    t,a,b,y=np.loadtxt('work/data.txt').T
    assert t[-1]*1e9>period*len(cases)-.01
    np.savez_compressed(f'work/{dt:g}ps.npz',t=t*1e9,a=a,b=b,y=y)
