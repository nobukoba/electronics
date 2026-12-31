"""Postprocess the 16 single-source openEMS runs and four controls."""
from pathlib import Path
import numpy as np,csv,sys,re
exec(Path('measure.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
f=np.arange(1,501)*1e7
runs=[('full',n) for n in range(1,17)]+[(m,n) for m in ('fine','bare') for n in (3,12)]
def desc(k):
    return ('IN' if k<8 else 'OUT')+str(k%8//2+1)+('_pcb' if k%2 else '_cable')
def save(name,cols,rows):
    with open(name+'.csv','w',newline='') as fp:
        w=csv.writer(fp);w.writerow(cols.split());w.writerows(rows)
def write_snp(path,mat):
    with open(path,'w',encoding='ascii') as fp:
        print('! Rev M passive model. 10 MHz to 5 GHz. Not measured.',file=fp)
        for j in range(16):print('! Port[%d] = %s'%(j+1,desc(j)),file=fp)
        print('# Hz S RI R 50',file=fp)
        for fi,s in zip(f,mat.transpose(2,0,1)):
            for j,row in enumerate(s):
                for l in range(0,16,4):
                    prefix=str(int(fi)) if l==j==0 else ' '
                    print(prefix,*['%.8e %.8e'%(z.real,z.imag) for z in row[l:l+4]],file=fp)
    values=np.fromstring(' '.join(l for l in Path(path).read_text().splitlines() if not l.startswith(('!','#'))),sep=' ').reshape(len(f),513)
    assert np.array_equal(values[:,0],f)
    assert np.max(abs((values[:,1::2]+1j*values[:,2::2]).reshape(-1,16,16).transpose(1,2,0)-mat))<1e-8
bands=[];checks=[];pulse=[];fine=[];all_s={};raws={};tails={};detail=[]
for mode,source in runs:
    name=mode+str(source);j=source-1
    log=Path(name+'.log').read_text(encoding='utf-8-sig')
    assert 'Unused primitive' not in log and 'Time for ' in log,name
    u,i=traces(name)
    raw=spec(u,i,f,j,taper=0)
    ref=np.load(name+'.npz')['S']
    delta=np.max(abs(raw-ref))
    assert delta<1e-5,(name,delta)
    s=spec(u,i,f,j)
    tail=spec(u,i,f,j,part=.9)
    all_s[name]=s;raws[name]=raw;tails[name]=tail
    np.savetxt(name+'.csv',np.c_[f/1e6,db(s).T],delimiter=',',fmt='%.6f',header='MHz,'+','.join(desc(k) for k in range(16)),comments='')
    steps=int(re.search(r'Time for (\d+) iterations',log)[1])
    end=float(re.findall(r'\((-\s*[\d.]+)dB\)',log)[-1].replace(' ',''))
    grid=re.search(r'size: (\d+x\d+x\d+)',log)[1]
    checks.append([name,grid,steps,round(u[0,-1,0]*1e9,4),end,round(np.sum(abs(raw)**2,axis=0).max(),7),delta,np.max(abs(s-tail)),np.max(abs(raw-s))])
    for key,ix in zones(j).items():
        for mhz in [500,1000,3000,5000]:
            n=mhz//10
            y=db(s[ix,:n]);r,k=np.unravel_index(y.argmax(),y.shape)
            bands.append([name,desc(j),key,mhz,desc(ix[r]),10*(k+1),y.max(),db(raw[ix,:n]).max(),db(tail[ix,:n]).max(),db(s[ix,n-1]).max()])
        if key not in ('adjacent','opposite'):continue
        for edge in (.5,1,2):
            amp=1.65 if j<8 else -.8
            sig=amp*.2*np.sinc(f*20e-9)*np.exp(-.5*(2*np.pi*f*edge*1e-9/2.5631)**2-2j*np.pi*f*35e-9)
            v=np.abs(np.fft.irfft(np.c_[np.zeros(len(ix)),s[ix]*sig],n=10000,axis=1)*1e7)
            pulse.append([name,desc(j),key,edge,desc(ix[v.max(axis=1).argmax()]),v.max()])
    for key in ('adjacent','opposite'):
        ix=zones(j)[key]
        k=np.unravel_index(abs(s[ix]).argmax(),s[ix].shape)[1]
        fs=np.arange(max(10,(k+1)*10-60),min(5000,(k+1)*10+60)+1)*1e6
        for label,part,taper in [('taper',1,.25),('raw',1,0),('short',.9,.25)]:
            z=db(spec(u,i,fs,j,part,taper)[ix])
            r,k2=np.unravel_index(z.argmax(),z.shape)
            detail.append([name,desc(j),key,label,desc(ix[r]),round(fs[k2]/1e6),z.max()])
def matrix(series):return np.stack([series['full'+str(n)] for n in range(1,17)],axis=1)
S=matrix(all_s);R=matrix(raws);T=matrix(tails)
assert np.isfinite(S).all()
np.savez_compressed('network.npz',freq_Hz=f,windowed=S,raw=R)
write_snp('M54F.s16p',R)
save('convergence','run grid steps ns residual_dB max_column_power max_reconstruction_error max_tail_delta max_raw_window_delta',checks)
save('bands','run src group limit_MHz rx peak_MHz peak_dB raw_peak_dB short_peak_dB edge_dB',bands)
save('peaks','run src group window rx MHz dB',detail)
save('pulse','run src region edge_ns rx peak_mV',pulse)
for source in [3,12]:
    j=source-1
    a=all_s['full'+str(source)];b=all_s['fine'+str(source)]
    for mhz in (1000,5000):
        n=mhz//10
        for key,ix in zones(j).items():
            fine.append([desc(j),mhz,key,db(a[ix,:n]).max(),db(b[ix,:n]).max(),abs(a[ix,:n]-b[ix,:n]).max()])
save('mesh','src limit_MHz group standard_peak_dB fine_peak_dB max_complex_delta',fine)
for label,A in [('raw',R),('windowed',S)]:
    sv=np.linalg.svd(A.transpose(2,0,1),compute_uv=False)[:,0]
    rec=abs(A-A.transpose(1,0,2)).max(axis=(0,1))
    print(label,'max singular',sv.max(),'reciprocity',rec.max())
    save('audit_'+label,'MHz sigma_max reciprocity_max',zip(f/1e6,sv,rec))
# Four coherent cable-side inputs or four coherent board-side output drivers.
mixed=[]
for sources in ([0,2,4,6],[9,11,13,15]):
    for k in range(16):
        active=[j for j in sources if j//2!=k//2]
        sig=(1.65 if sources[0]==0 else -.8)*.2*np.sinc(f*20e-9)*np.exp(-.5*(2*np.pi*f*1e-9/2.5631)**2-2j*np.pi*f*35e-9)
        v=np.fft.irfft(np.c_[np.zeros(len(active)),S[k,active]*sig],n=10000,axis=1)*1e7
        mixed.append([desc(k),' '.join(desc(j) for j in active),np.max(abs(v.sum(0))),np.sum(abs(v).max(axis=1))])
save('simultaneous','receiver sources synchronous_mV sum_of_abs_peaks_mV',mixed)
