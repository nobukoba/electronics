"""Measure independent forward / reverse line checks on the raw 16 drives."""
import csv
import numpy as np
from measure import traces,spec,db
f=np.array([1e7,1e8,1e9,3e9,5e9])
with open('ports.csv','w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow('source load MHz S11_dB thru_dB load_real_ohm load_imag_ohm'.split())
    for j in range(16):
        u,i=traces('full'+str(j+1))
        k=j^1
        s=spec(u,i,f,j)
        def FT(a):
            t,x=a[k].T
            m=len(t)//4
            w=np.ones(len(t));w[-m:]=.5+.5*np.cos(np.linspace(0,np.pi,m))
            return (x*w)@np.exp(-2j*np.pi*np.outer(t,f))
        z=-FT(u)/FT(i)
        assert np.isfinite(z).all() and np.max(abs(z[:3]-50))<2
        for h,hz in enumerate(f):
            w.writerow([j+1,k+1,int(hz/1e6),*np.round([db(s[j,h]),db(s[k,h]),z[h].real,z[h].imag],6)])
