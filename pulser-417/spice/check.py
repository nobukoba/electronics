"""Matched cable approximation. Linear ramps, constant driver resistance."""
from math import exp
from itertools import product

def pulse(vdd,ron,c):
    rs = 85+ron
    load = 1/(1/50+1/100)
    tau = (rs+load)*c
    step = 0.01  # ns
    decay = exp(-step/tau)
    y = 0
    samples=[]
    for i in range(2000):
        slope = -vdd if i<100 else vdd if 800<=i<900 else 0
        y = y*decay + slope*load*c*(1-decay)
        samples.append(y)
    peak=min(samples)
    return peak,step*sum(y<peak/2 for y in samples),max(samples)

if __name__=='__main__':
    nominal=pulse(3.3,15,4.7)
    assert -0.83<nominal[0]<-0.82 and abs(nominal[1]-8)<0.05
    print('nominal (V, ns, V)',nominal)
    results=[pulse(*p) for p in product((3.2,3.3,3.4),(5,15,25),(3.76,4.7,5.64))]
    for col in zip(*results):
        print(round(min(col),4),round(max(col),4))
