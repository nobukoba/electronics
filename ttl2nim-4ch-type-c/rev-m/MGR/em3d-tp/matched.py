"""IN3 sensitivity. Match the record length in seconds, not the end energy."""
import numpy as np,csv
from measure import traces,spec,db,zones

runs={k:traces(k) for k in ['full5','fine5','loss5','fineloss5','floating5','loaded5']}
end=min(u[0,-1,0] for u,i in runs.values())
with open('matched.csv','w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow('run fraction ns adj1_dB peak_MHz IN2_dB IN2_pulse_uV'.split())
    for tag,(u,i) in runs.items():
        for part in [.5,.75,1.]:
            n=np.searchsorted(u[0,:,0],end*part,side='right')
            def scatter(f):return spec(u[:,:n],i[:,:n],f*1e6,4)
            f=np.arange(10.,5001.,10.)
            S=scatter(f)
            ix=zones(4)['adjacent']
            center=f[abs(S[2]).argmax()]
            fs=np.arange(max(10,center-10),min(5000,center+10)+.01,.25)
            y=db(scatter(fs)[2]);k=y.argmax()
            pulse=1.65*.2*np.sinc(f*.02)*np.exp(-.5*(2*np.pi*f*.001/2.5631)**2-2j*np.pi*f*.035)
            v=np.fft.irfft(np.r_[0,S[2]*pulse],n=10000)*1e10
            w.writerow([tag,part,*np.round([u[0,n-1,0]*1e9,db(S[ix,:100]).max(),fs[k],y[k],abs(v).max()],5)])
