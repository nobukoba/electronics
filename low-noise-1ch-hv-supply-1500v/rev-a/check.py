"""Ideal buffered monitor, nominal 0-5 V, positive magnitude."""
from itertools import product
from math import log
for v in [0,240,500,1000,1500]:
    vals=[]
    for a,b,load in product([.999,1.001],[.999,1.001],[1e6,10e6]):
        vals.append(v/300*(30000*b)/(70000*a+30000*b)*load/(load+100))
    print(f'{v:4} V   {min(vals):.6f} .. {max(vals):.6f} V')
    assert max(abs(u-v/1000) for u in vals)<.0023
for c in [1e-9,10e-9,100e-9]:
    print(f'{c*1e9:.0f} nF   {0.5*c*1500**2*1e3:.3f} mJ   {150e6*c*log(1500/30):.3f} s to 30 V (ideal)')
