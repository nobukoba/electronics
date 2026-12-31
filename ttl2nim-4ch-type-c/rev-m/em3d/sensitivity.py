from pathlib import Path
import numpy as np,csv,re
exec(Path('measure.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
f=np.arange(1,501)*1e7
with open('sensitivity.csv','w',newline='') as fp:
 w=csv.writer(fp)
 w.writerow('run steps residual_dB record_ns fraction group peak_receiver peak_MHz peak_dB max_difference_to_standard max_diff_at_1GHz_or_less'.split())
 for name in ('extended5','lowerloss3'):
    j=int(name[-1])-1
    trace=Path(name+'.log').read_text()
    assert 'Unused primitive' not in trace and 'Time for ' in trace
    steps=int(re.search(r'Time for (\d+) iterations',trace)[1])
    end=float(re.findall(r'\((-\s*[\d.]+)dB\)',trace)[-1].replace(' ',''))
    u,i=traces(name)
    assert np.max(abs(spec(u,i,f,j,taper=0)-np.load(name+'.npz')['S']))<1e-5
    a,b=traces('full'+name[-1])
    for part in [1,.9]:
        v=spec(u,i,f,j,part=part)
        standard=spec(a,b,f,j)
        for group,ix in zones(j).items():
            delta=abs(v[ix]-standard[ix])
            k=np.unravel_index(abs(v[ix]).argmax(),v[ix].shape)[1]
            fs=np.arange(max(10,(k+1)*10-60),min(5000,(k+1)*10+60)+1)*1e6
            h=spec(u,i,fs,j,part=part)[ix]
            r,q=np.unravel_index(abs(h).argmax(),h.shape)
            w.writerow([name,steps,end,round(u[0,-1,0]*1e9,4),part,group,ix[r]+1,round(fs[q]/1e6),round(db(h[r,q]),6),delta.max(),delta[:,:100].max()])
