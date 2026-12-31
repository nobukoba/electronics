"""Pass path to previous raw MGR runs to reproduce equal-record field comparisons."""
import csv,sys,os
from pathlib import Path
import numpy as np
from measure import spec,db,traces,zones
def read(path):
 with open(path,newline='') as f:return list(csv.DictReader(f))
def out(path,header,rows):
 with open(path,'w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(header.split());w.writerows(rows)
def match(root):
 rows=[]
 for n in [f'full{i}' for i in range(1,17)]+['fine5','loss5','fineloss5','local5']:
    (a,b),(u,i)=(traces('before/full5'),traces('after/full5')) if n=='local5' else (traces(root/n),traces(n))
    N=min(a.shape[1],u.shape[1])
    assert np.max(abs(a[0,:N,0]-u[0,:N,0]))<1e-15
    j=int(n[4:])-1 if n.startswith('full') else 4
    ix=zones(j)['adjacent']
    def evaluate(x,y):
        def adj(f):return spec(x[:,:N],y[:,:N],f*1e6,j)[ix]
        f=np.arange(10,5001,10)
        s=adj(f)
        level=db(s)
        c=f[level.max(axis=0).argmax()]
        q=np.arange(max(10,c-10),min(5000,c+10)+.001,.25)
        z=db(adj(q))
        l,k=np.unravel_index(z.argmax(),z.shape)
        pulse=(1.65 if j<8 else -.8)*.2*np.sinc(f*.02)*np.exp(-.5*(2*np.pi*f*.001/2.5631)**2-2j*np.pi*f*.035)
        mv=np.fft.irfft(np.c_[np.zeros(len(ix)),s*pulse],n=10000,axis=1)*1e10
        return np.array([level[:,:100].max(),level[:,:300].max(),z[l,k],q[k],ix[l]+1,abs(mv).max()])
    old=evaluate(a,b);new=evaluate(u,i)
    rows.append([n,round(a[0,N-1,0]*1e9,4),*np.round(np.r_[old,new,new-old][[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,17]],6)])
 out('paired-field.csv','run ns old1_dB old3_dB old5_dB old_MHz old_port old_uV tp1_dB tp3_dB tp5_dB tp_MHz tp_port tp_uV change1_dB change3_dB change5_dB change_MHz change_uV',rows)
def compare(old):
 def indexed(path):
    return {tuple(r[k] for k in ['V','length_m','load_pF','width_ns','driven','observed']):r for r in read(path) if r['role']=='active'}
 a=indexed(old/'linked.csv');b=indexed('linked.csv')
 assert set(a)==set(b) and len(a)==216
 def dv(key,name):
    return round(1000*(float(b[key][name])-float(a[key][name])),4)
 rows=[[*k,a[k]['step_ps'],b[k]['step_ps'],dv(k,'lead_ns'),dv(k,'tail_ns'),dv(k,'width400_ns'),dv(k,'rxMin')] for k in a]
 out('paired-edge.csv','V length_m load_pF width_ns driven observed old_step_ps tp_step_ps lead_ps tail_ps width400_ps min_mV',rows)
 for tail in range(4,0,-1):
    print('delta',tail,min(x[-tail] for x in rows),max(x[-tail] for x in rows))
 print('different step',sum(r[6]!=r[7] for r in rows))
if __name__=='__main__':
 if len(sys.argv)>1:match(Path(sys.argv[1]))
 if len(sys.argv)==1 and Path('linked.csv').exists():compare(Path(os.environ['PRIOR']) if 'PRIOR' in os.environ else Path('../em3d'))
