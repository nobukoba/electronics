import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
x,g,*_=np.loadtxt(root.parent/'spice/profiles.csv',delimiter=',',skiprows=1).T
def model(rows):
    a,b,c,d,r,j,e=np.array(rows).T[:,:,None]
    n=1024
    s=2j*np.pi*np.fft.rfftfreq(n,.0625)[None,:];s[0,0]=1e-10
    def z(cap):return .6*s+.1+1000/(s*cap)
    load=1/(1/50+s*.001)
    y=1/(load+2*s)+s*.001
    v=1+2*s/load
    def series(v,y,w):
        q=1+w*y
        return v*q,y/q
    v,y=series(v,y,z(4700))
    y=y+1/b+1/z(c)
    v,y=series(v,y,a+.35*s)
    y+=1/z(e)
    v,y=series(v,y,z(d)+j+.35*s)
    y+=s*.0005
    v,y=series(v,y,r+.35*s)
    y+=s*.00055+1/22000
    v,y=series(v,y,35+s)
    h=2500/v/(1-np.exp(-s*.0625))
    h[:,0]=0
    f=np.fft.irfft(h,axis=1)
    f-=f[:,[-20]]
    y=np.roll(f,50,axis=1)
    peak=np.max(y,axis=1)
    ix=np.argmax(y>=peak[:,None]/2,axis=1)
    ref=-g[::5]
    t=x[::5]
    score=[]
    for i,k in enumerate(ix):
        v=y[i]
        u=k-(v[k]-peak[i]/2)/(v[k]-v[k-1])
        w=np.interp(t/.0625+u,np.arange(n),v)
        score.append(np.mean((w-ref)**2)**.5)
    return np.c_[peak,score]
if __name__=='__main__':
    import itertools,csv
    opts=list(itertools.product([.03,2.2,5.1,10,15,22],[820,2200,3900,10000],[1,2.2,3.9,5.6,8.2,10,15,18,22],[22,27,30,33],[10,15,18,22],[.03,2.2,5.1,10,15],[1,3.9,8.2,10,15,18,22,27]))
    results=[]
    for i in range(0,len(opts),128):
        batch=opts[i:i+128]
        results.extend(np.c_[batch,model(batch)])
    rows=np.array(results)
    rows=rows[np.argsort(rows[:,8]+abs(rows[:,7]-800)*.6)]
    np.savetxt(root/'linear.csv',rows[:300],delimiter=',',header='R5,R6,C9,C10,R9,L1_ohm,C12,peak,rmse',comments='',fmt='%.4f')
    print(rows[:6])
