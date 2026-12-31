"""Full-wave 7-port or elbow two-port to positive lumped elements."""
from fit_sma import fit,response,net,here,np,sys
import re
em=here.parent/'em'
folder=here.parent/'timing/multi'
folder.mkdir(exist_ok=True)
source=(folder.parent/'match/Y1M/Y1M.cir').read_text()
names=['out','jack','match','mid','ac','post','pin']
freq=np.arange(301)*1e7
def extract(raw,n,stop):
    t,vs,*v=raw.T
    taper=np.cos(np.clip((t-stop+150)/150,0,1)*np.pi/2)**2
    ph=np.exp(-2j*np.pi*1e-12*freq[:,None]*t)*taper
    return (2*(ph@np.array(v).T)/(ph@vs)[:,None]).reshape(-1,n,n).transpose(0,2,1)-np.eye(n)
def touch(label,s):
    n=s.shape[1]
    with (folder/f'{label}.s{n}p').open('w') as fp:
        print('! 50 ohm PEC, raw finite time FDTD. Ports:',*names[:n],file=fp)
        print('# Hz S RI R 50',file=fp)
        for f,m in zip(freq,s):
            if n==2:
                print(f,*m.T.copy().reshape(-1).view(float),file=fp)
            else:
                for i,row in enumerate(m):
                    for j in range(0,n,4):
                        print(f if i==j==0 else ' ',*['%.9g'%v for v in row[j:j+4].copy().view(float)],file=fp)
def synth(s,n,distributed=False):
    # 50-ohm-loaded ladder with open other nodes. Fit added capacitances
    # by minimizing the KCL residual under each of the seven source drives.
    ps=fit(freq,s[:,:2,:2])
    v=np.tile(np.eye(n,dtype=complex),(len(freq),1,1))
    v[:,:2,:2]=(response(freq,ps)+np.eye(2))/2
    if n==2:return net(ps),2*v-np.eye(n)
    target=(s+np.eye(n))/2
    pairs=[(a,b) for a in range(2,n) for b in range(-1,a)]
    basis=[]
    for a,b in pairs:
        q=np.eye(n)[a].copy()
        if b>=0:q[b]-=1
        basis.append(np.outer(q,q))
    jw=2j*np.pi*freq[:,None,None]*50e-12
    weight=1/np.sqrt(1+(freq[:,None,None]/1e9)**4)
    def flatten(x):
        return (x*weight).copy().reshape(-1).view(float)
    A=np.array([flatten(jw*(v@b@target)) for b in basis]).T
    rhs=flatten(v-target)
    gram=A.T@A
    g=A.T@rhs
    x=np.zeros(len(g))
    for _ in range(500):
        last=x.copy()
        for i in range(len(g)):
            x[i]=max(0,x[i]+(g[i]-gram[i]@x)/gram[i,i])
        if max(abs(last-x))<1e-11:break
    assert max(abs(last-x))<1e-8
    x[x<1e-6]=0
    if distributed:
        # Add a finite series inductance in each of the five shunt branches.
        # Pole frequencies constrained above the fit band.
        selves=[pairs.index((a,-1)) for a in range(2,7)]
        grid=np.arange(0,0.81,.01)
        w=(freq/3e9)**2
        op=jw[:,None]*np.array(basis)[None]
        base=np.einsum('i,fijk->fjk',x,op)
        poles=[]
        for i in selves:
            score=[]
            for frac in grid:
                temp=base+op[:,i]*x[i]*(1/(1-frac*w)-1)[:,None,None]
                res=v-target-v@temp@target
                score.append(np.sum(abs(res)**2))
            frac=grid[np.argmin(score)]
            poles.append(frac)
            base+=op[:,i]*x[i]*(1/(1-frac*w)-1)[:,None,None]
        lines=net(ps)
        for i,((a,b),val) in enumerate(zip(pairs,x)):
            if not val:continue
            end=names[b] if b>=0 else 'vp'
            if b<0 and poles[a-2]>0:
                L=poles[a-2]/((2*np.pi*3e9)**2*val*1e-12)
                end=f'via{a}'
                lines+=f'LM{a} {end} vp {L:.10g}\n'
            lines+=f'CM{a}{b+1} {names[a]} {end} {val:.10g}p\n'
        return lines,2*np.linalg.solve(np.eye(n)+v@base,v)-np.eye(n)
    lines=net(ps)+''.join(f'CM{a}{b+1} {names[a]} {names[b] if b>=0 else "vp"} {val:.10g}p\n' for (a,b),val in zip(pairs,x) if val)
    C=np.einsum('i,ijk->jk',x,basis)
    return lines,2*np.linalg.solve(np.eye(n)+jw*(v@C),v)-np.eye(n)
def build(label):
    n=2 if label=='lemo' else 7
    raw=np.load(em/'seven0.2.npz')['raw'] if n==7 else np.loadtxt(em/'lemoports0.2.csv',delimiter=',',skiprows=1)
    assert raw.shape[1]==n*n+2
    s=extract(raw,n,1020)
    early=extract(raw,n,760)
    if label!="wide":touch(label,s)
    inc,est=synth(s,n,label=="wide")
    maximum=lambda a:np.abs(a).max((1,2))
    sigma=lambda a:np.linalg.svd(a,compute_uv=False)[:,0]
    assert max(sigma(est))<1.000001
    errors=np.c_[freq,maximum(s-s.transpose(0,2,1)),maximum(s-early),sigma(s),sigma(est),maximum(est-s),abs(est[:,1,0]-s[:,1,0])]
    np.savetxt(folder/(label+'-fit.csv'),errors,delimiter=',',header='Hz,reciprocity,window,sigmaRaw,sigmaFit,maxErr,S21Err',comments='',fmt='%.9g')
    for k in (100,300):print(label,errors[:k+1].max(0),s[100,1,0])
    circuit=source.split('* 50 ohm S fit')[0]+inc+'Tcable'+source.split('Tcable')[1]
    if n==7:
        circuit=re.sub(r'(?m)^C(?:pcb[0-4]|couple[0-4][0-4]) .*\n','',circuit)
    (folder/(label+'.cir')).write_text('* '+label+' 0.20mm experimental fit\n'+circuit)
if __name__=='__main__':
    for label in sys.argv[1:]:build(label)
