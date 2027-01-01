"""Active, simultaneous matched voltage transfer. Not individual Sij."""
import csv,sys
from pathlib import Path
import numpy as np
from scipy.special import ndtr
here=Path(__file__).resolve().parent
def write(name,head,rows):
    with (here/name).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def crossings(t,v,q):
    i=np.flatnonzero(np.diff(v>q))
    return t[i]+(q-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i])
def metric(t,v):
    x=[crossings(t,v,q) for q in (-100,0,100)]
    ok=all(len(a)==4 for a in x) and v[0]<-100 and v[-1]<-100
    return [int(ok),*(len(a) for a in x),*[round(a[2]-a[1],5) if len(a)==4 else '' for a in x[:2]],
            round(x[1][0],5) if len(x[1]) else '',round(v.min(),3),round(v.max(),3)]
def read(mode):
    path=here/'work'/mode
    def series(k):
        a=[np.loadtxt(path/f'port_{k}t_{i}',comments='%').T for i in range(1,65)]
        n=min(x.shape[1] for x in a)
        return a[0][0,:n]*1e9,np.array([x[1,:n] for x in a])
    tv,v=series('u');ti,i=series('i')
    n=min(len(tv),len(ti))
    t=tv[:n]
    x=np.column_stack([t,ti[:n],v[:,:n].T,i[:,:n].T])
    np.savez_compressed(here/(mode+'-ports.npz'),samples=x)
def transfer(mode,f,end):
    data=np.load(here/(mode+'-ports.npz'))['samples']
    t,u=data[:,:2].T
    assert t[-1]>=end-.01,(mode,t[-1],end)
    def ft(t,y):
        win=.5+.5*np.cos(np.pi*np.clip((t/end-.75)*4,0,1))
        return y.T@(win[:,None]*np.exp(-2j*np.pi*t[:,None]*f))
    v=ft(t,data[:,2:66]);i=100*ft(u,data[:,66:])
    a=(v+i)/2;b=(v-i)/2
    # Equal excitations. Average incident reference avoids division by an inactive port.
    mask=np.arange(32)%2==0 if mode=='even' else np.ones(32,dtype=bool)
    ref=a[:32][mask].mean(axis=0)
    res=np.max(abs(a[32:]/ref),axis=0)
    return b[32:]/ref,b[:32]/ref,res
def analyze(mode,end):
    f=np.arange(321)/32
    h,r,e=transfer(mode,f,end)
    print(mode,end,'0,1,3,5,10 GHz: min/max |through|, worst |return|, load incident')
    for k in (0,32,96,160,320):
        print(k//32,np.round([min(abs(h[:,k])),max(abs(h[:,k])),max(abs(r[:,k])),e[k]],4))
    write(mode+'-active.csv','channel GHz through_real through_imag return_real return_imag',
        ([ch,f[k],*np.round([h[ch,k].real,h[ch,k].imag,r[ch,k].real,r[ch,k].imag],7)] for ch in range(32) for k in range(321)))
    return h
def apply(h,v):
    # Short double pulse, outer 4 ns at steady level. Low pass above excitation band.
    spec=np.fft.rfft(v,axis=-1)
    spec[:,:h.shape[1]]*=h
    spec[:,h.shape[1]:]=0
    return np.fft.irfft(spec,axis=-1)
if __name__=='__main__':
    for mode in sys.argv[1:]:
        read(mode)
        analyze(mode,.86 if mode=='fine' else 1.12 if mode=='even' else 1.55)
