"""Heavy case, varying just the driver rise/fall time and effective 1 ns gap."""
from pathlib import Path
import numpy as np,csv
from scipy.special import ndtr
root=Path(__file__).resolve().parent
a=np.loadtxt(root/'work/control-all-ac/run.dat').T
assert a.shape==(65,1537)
h=a[1::2]+1j*a[2::2]
# 128 ns periodic Gaussian-smoothed pair evaluated at the receiver valley.
f=np.arange(1537)/128
omega=2j*np.pi*f
t=np.arange(27.25,29.501,.005)
# Precompute the received band-limited impulse kernel from ngspice transfer functions.
rows=[]
for rt in range(300,651,50):
    gauss=np.exp(-.5*(2*np.pi*f*(rt*.001/1.683242))**2)
    for early in range(0,251,25):
        src=np.zeros_like(omega)
        for u,v in [(16,26),(27-early*.001,37)]:
            src[0]+=v-u
            src[1:]+=(np.exp(-omega[1:]*u)-np.exp(-omega[1:]*v))/omega[1:]
        # irfft accepts Fourier series coefficients scaled by N.
        z=np.fft.irfft(h*src*gauss*2*247*.011*200,n=25600)[:,5450:5901]-247*.011/(1/95+1/1000)
        low=z.min(1)
        rows.append([rt,early,int((low<-100).sum()),round(max(low),2),round((z<-100).sum(1).min()*.005,3)])
with (root/'edge.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('transition20_80_ps second_edge_early_ps valley_below_minus100_count shallowest_mV shortest_total_low_ns'.split());w.writerows(rows)
print([r for r in rows if r[1]==200])
print([r for r in rows if r[0]==600])
