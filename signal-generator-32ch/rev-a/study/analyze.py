"""8 single-ended 50-ohm ports, decompose into 4 differential ports."""
from pathlib import Path
import numpy as np, csv,sys
from scipy.special import ndtr
root=Path(__file__).resolve().parent
f=np.arange(321)/32
t=np.arange(16000)*.002
wave=700*(ndtr((t-4)*1.683242/.30)-ndtr((t-14)*1.683242/.30)+ndtr((t-15)*1.683242/.30)-ndtr((t-25)*1.683242/.30))
def calc(mode,end):
    def read(k):
        paths=[root/'work'/mode/f'port_{k}t_{i}' for i in range(1,9)]
        a=[np.loadtxt(p,comments='%').T for p in paths]
        n=min(x.shape[1] for x in a)
        s=a[0][0,:n]*1e9
        assert s[-1]>=end,(s[-1],end)
        w=.5+.5*np.cos(np.pi*np.clip(4*s/end-3,0,1))
        return np.array([x[1,:n] for x in a])@(w[:,None]*np.exp(-2j*np.pi*s[:,None]*f))
    v,i=read('u'),50*read('i')
    a,b=(v+i)/2,(v-i)/2
    diff=lambda x:x[::2]-x[1::2]
    ref=diff(a)[0]
    h=diff(b)/ref
    residual=np.max(abs(a[4:]/ref))
    print(mode,end,'residual',round(residual,5),'dc',h[:,0].real.round(4))
    return h
rows=[];params=[]
for mode in (sys.argv[1:] or ['both','fine','single','quiet']):
    for end in [.65,.95]:
        h=calc(mode,end)
        for ch in range(2):
            y=np.fft.irfft(h[ch+2]*np.fft.rfft(wave)[:len(f)],n=len(t))
            active=ch==0 or mode in ('both','fine')
            y-=350
            ix=np.flatnonzero(np.diff(y<-100))
            low=t[ix[2]]-t[ix[1]] if len(ix)==4 else ''
            rows.append([mode,end,ch,int(active),*np.round(abs(h[[ch,ch+2],32]),5),round(low,4) if low!='' else '',round(max(abs(y+350)),3) if not active else ''])
        if end==.95:
            for j,x in enumerate(f):
                params.append([mode,x,*np.round(np.stack([h[:,j].real,h[:,j].imag],axis=1).flatten(),8)])
for name,cols,values in [('bga','case window_ns ch active input_ratio_1GHz output_ratio_1GHz low100_ns off_peak_mV',rows),('frequency','case GHz in0_re in0_im in1_re in1_im out0_re out0_im out1_re out1_im',params)]:
    with (root/(name+'.csv')).open('w',newline='') as file:
        w=csv.writer(file);w.writerow(cols.split());w.writerows(values)
