"""Extract low-frequency line parameters from the MGR 16-port simulation."""
import sys
from pathlib import Path
import numpy as np,zipfile,csv
with zipfile.ZipFile('MGR-TP-s16p.zip') as z:
    lines=z.read('MGR-TP.s16p').decode().splitlines()
d=np.fromstring(' '.join(l for l in lines if not l.startswith(('!','#'))),sep=' ').reshape(-1,513)
f=d[:,0]; w=2*np.pi*f
S=(d[:,1::2]+1j*d[:,2::2]).reshape(-1,16,16)

P=np.repeat(np.eye(8),2,axis=0)
D=P*np.tile([1,-1],8)[:,None]
I=np.eye(16)
Y=P.T@np.linalg.solve(I+S,I-S)@P/50
Z=50*D.T@np.linalg.solve(I-S,I+S)@D
C=Y.imag*1e12/w[:,None,None]
L=Z.imag*1e9/w[:,None,None]
assert S.shape==(500,16,16) and np.array_equal(f,np.arange(1,501)*1e7)
names=['IN1','IN2','IN3','IN4','NIM1','NIM2','NIM3','NIM4']
band=(f>=50e6)&(f<=200e6)
def save(file,head,rows):
    with open(file+'.csv','w',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(head.split())
        writer.writerows(rows)
def stats(v):
    x=v[band]
    return np.round([np.median(x),min(x),max(x)],6)
def line(j):
    # Independent check using both directions of the terminated two-port.
    a,b,c,e=S[:,j,j],S[:,j,j^1],S[:,j^1,j],S[:,j^1,j^1]
    B=50*((1+a)*(1+e)-b*c)/(2*c)
    Y21=((1-a)*(1-e)-b*c)/(100*c)
    return Y21.imag/w*1e12,B.imag/w*1e9
rows=[];pairs=[]
for idx,n in enumerate(names):
    a=C[:,idx,idx];b=L[:,idx,idx]
    assert np.all(a[band]>0) and np.all(b[band]>0)
    c,l=line(idx*2)
    assert np.max(abs((a-c)[band]))<.06 and np.max(abs((b-l)[band]))<.1
    rows.append([n,*stats(a),*stats(b),stats(c)[0],stats(l)[0]])
    if idx%4==3:continue
    j=idx+1
    mutual=-500*(C[:,idx,j]+C[:,j,idx])
    induct=500*(L[:,idx,j]+L[:,j,idx])
    pairs.append([n,names[j],*stats(mutual),*stats(induct)])
save('line-parameters','line C_pF min_pF max_pF L_nH min_nH max_nH ABCD_pF ABCD_nH',rows)
save('adjacent-parameters','a b Cm_fF min_fF max_fF M_pH min_pH max_pH',pairs)
# Compare single-source runs on identical time windows. Only this part needs raw openEMS traces.
if '--raw' in sys.argv:
    from measure import traces,spec
    data={n:traces(n) for n in ['full5','fine5','loaded5','loss5','fineloss5']}
    end=min(u[0,-1,0] for u,i in data.values())
    raw=[]
    for n,(u,i) in data.items():
        k=np.searchsorted(u[0,:,0],end,side='right')
        r,t=spec(u[:,:k],i[:,:k],f[band],4)[4:6]
        for freq,x,y in zip(f[band],r,t):
            raw.append([n,freq,*[x.real,x.imag,y.real,y.imag]])
    save('in3-waves','run Hz S55_re S55_im S65_re S65_im',raw)
with open('in3-waves.csv') as fp: raw=list(csv.DictReader(fp))
rows=[]
for n in dict.fromkeys(r['run'] for r in raw):
    a=np.array([list(map(float,list(r.values())[1:])) for r in raw if r['run']==n])
    assert np.array_equal(a[:,0],f[band])
    r=a[:,1]+1j*a[:,2];t=a[:,3]+1j*a[:,4]
    c=((1-r)/t).imag/w[band]*1e12/50
    l=((1+r)/t).imag/w[band]*1e9*50
    rows.append([n,*np.round([np.median(c),np.median(l)],6)])
save('in3-sensitivity','run proxy_pF proxy_nH',rows)
print('8 lines, 6 adjacent pairs, 5 single-source checks OK')
