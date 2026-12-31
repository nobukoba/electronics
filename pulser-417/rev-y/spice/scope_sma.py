"""Illustrative Gaussian magnitude response. Removes instrument group delay."""
from pathlib import Path
import sys,csv,numpy as np
here=Path(__file__).resolve().parent
def measure(h):
    t,v=np.loadtxt(here/f'wave{h}-fine.csv',delimiter=',',skiprows=1).T
    dt=t[1]-t[0]
    def report(y):
        i=y.argmin()
        m=-y[i]/2
        a=np.where(-y[:i]<m)[0][-1]
        b=i+np.where(-y[i:]<m)[0][0]
        left=np.interp(m,-y[a:a+2],t[a:a+2])
        right=np.interp(m,-y[b-1:b+1][::-1],t[b-1:b+1][::-1])
        sub=np.where((t>=19)&(t<38))[0]
        k=sub[y[sub].argmin()]
        # Identify all negative crossings following recovery, relative to peak.
        crossings=[np.count_nonzero((y[:-1]>-r)&(y[1:]<=-r)&(t[1:]>18)) for r in (5,10,15,20)]
        return [y[i],right-left,y[(t>=-5)&(t<0)].max(),y[k],t[k]-t[i],*crossings]
    with (here/f'scope{h}.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('band_MHz peak_mV width_ns preMax_mV secondary_mV delay_ns crossings5 crossings10 crossings15 crossings20'.split())
        for band in (0,500,1000,3000):
            if not band:y=v
            else:
                # Gaussian sigma in ns for -3.01 dB at band
                sigma=np.sqrt(np.log(2))/(2*np.pi*band*.001)
                r=int(np.ceil(7*sigma/dt))
                g=np.exp(-.5*(np.arange(-r,r+1)*dt/sigma)**2)
                y=np.convolve(np.pad(v,r,mode='edge'),g/g.sum(),mode='valid')
            w.writerow([band or 'unfiltered',*np.round(report(y),6)])
if __name__=='__main__':
    for h in sys.argv[1:]:measure(h)
