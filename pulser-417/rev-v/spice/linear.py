import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
x,g,*_=np.loadtxt(root.parents[1]/'rev-u/spice/direct.csv',delimiter=',',skiprows=1).T
def model(rows):
    a,b,c,d,r,j,e,l2,rd,hp=np.array(rows).T[:,:,None]
    n=512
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
    v,y=series(v,y,a+.35*s+1/(1/(.028*l2+s*l2)+.00012*s))
    y+=1/z(e)
    v,y=series(v,y,z(d)+1/(1/((s+.035)*j)+.000095*s+1/(rd+.35*s)))
    y+=s*.00063+1/z(hp)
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
    rng=np.random.default_rng(417)
    choices=[[0,0,0,2.2,5.1,10],[470,1000,2200,3900,10000,22000],[1,2.2,3.9,5.6,6.8,8.2,10,12],[24,27,30],[18,22,27,33],[47,56,68,82,100],[1,2.2,3.9,5.6,6.8,8.2,10,12],[.001,6.8,10,15,22,27,33,39,47,56],[330,470,680,1000,2200,1e6],[.001,1,2.2,3.9,5.6,6.8,10]]
    def rank(batch):
        z=np.vstack([model(batch[i:i+256]) for i in range(0,len(batch),256)])
        return np.c_[batch,z][np.argsort(z[:,1]+.4*abs(z[:,0]-800))]
    best=rank(np.array([rng.choice(c,30000) for c in choices]).T)
    for k in range(4):
        new=np.repeat(best[:300,:10],30,axis=0)
        for i,c in enumerate(choices):
            mask=rng.random(len(new))<.25
            new[mask,i]=rng.choice(c,sum(mask))
        best=rank(np.unique(np.vstack([new,best[:500,:10]]),axis=0))
    np.savetxt(root/'linear.csv',best[:500],delimiter=',',header='R5,R6,C9,C10,R9,L1,C12,L2,Rd,C14,peak,rmse',comments='',fmt='%.4f')
