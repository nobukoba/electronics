from pathlib import Path
import csv,sys,numpy as np,re
def db(x):return 20*np.log10(np.maximum(abs(x),1e-16))
def traces(name):
    # Live solver may have partial last lines; read through last complete newline.
    traces=[]
    for typ in 'ui':
        for n in range(1,17):
            raw=(Path(name)/('port_'+typ+'t_'+str(n))).read_bytes()
            data=np.loadtxt(raw[:raw.rfind(b'\n')].splitlines(),comments='%')
            traces.append(data)
    a=np.stack([v[:min(map(len,traces))] for v in traces])
    return a[:16],a[16:]
def spec(u,i,f,j,part=1,taper=.25):
    def transform(t):
        n=int(t.shape[1]*part)
        w=np.ones(n)
        if taper:
            m=int(taper*n)
            w[-m:]=.5+.5*np.cos(np.linspace(0,np.pi,m))
        return (t[:,:n,1]*w)@np.exp(-2j*np.pi*np.outer(t[0,:n,0],f))
    U=transform(u);I=transform(i)
    # All non-driven ports terminate in the real reference R.
    # Their total voltage is the outgoing wave. Only the source requires I.
    inc=(U[j]+50*I[j])/2
    assert np.isfinite(inc).all() and np.min(abs(inc))>1e-12 and np.any(i[j,:,1])
    result=U/inc
    result[j]-=1
    return result
def zones(j):
    return dict(reflection=[j],through=[j^1],
        adjacent=[k for k in range(16) if k//8==j//8 and abs(k//2-j//2)==1],
        opposite=[k for k in range(16) if k//8!=j//8])
if __name__=='__main__':
 for name in sys.argv[1:]:
    try:
        j=int(re.search(r'\d+',name)[0])-1
        u,i=traces(name); f=np.arange(1,501)*1e7
        S=spec(u,i,f,j)
        print(name,round(u[0,-1,0]*1e9,2),'ns',np.round(db(S[[j,j^1]][:,[99,299,499]]),2).tolist(),'max power',round(np.max((abs(S)**2).sum(0)),4),'peak adj/opp',*[round(db(S[zones(j)[g]]).max(),1) for g in ['adjacent','opposite']])
    except Exception as e:print(name,str(e)[:80])
