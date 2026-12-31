"""Replace the entire prior output interconnect. Do not edit baseline Y.cir."""
import csv,tempfile,sys
from concurrent.futures import ThreadPoolExecutor
import simulate
from fit_sma import *
def circuit(h):
    s=(here/'Y.cir').read_text()
    if h=='old':return s
    i=s.index('Cvia out')
    j=s.index('Tcable jack')
    return s[:i]+(here/f'sma{h}.inc').read_text()+s[j:]
def trial(job):
    h,tag,params,line=job
    m,t,v=simulate.run(('linked',params),line=line)
    j=v.argmin()
    assert np.isfinite(v).all()
    pk=t[j]
    t-=pk
    z=[h,tag,-m[0],*m[1:6],pk]
    for start,end in [(10,15),(15,50),(50,100),(100,130),(130,500),(500,1450)]:
        q=np.where((t>=start)&(t<end))[0]
        if end>t[-1] or not len(q):z.extend(['']*4);continue
        a=q[v[q].argmin()];b=q[v[q].argmax()]
        z.extend([v[a],t[a],v[b],t[b]])
    if tag in ('fine','long','nom'):
        sample=np.arange(-10,65,.01) if tag!='long' else np.arange(-10,1450,.05)
        np.savetxt(here/f'wave{h}-{tag}.csv',np.c_[sample,np.interp(sample,t,v)],delimiter=',',header='ns,mV',comments='',fmt='%.8g')
    print(h,tag,np.round([z[2],z[3],z[6],z[7],z[13],z[14]],5),flush=True)
    return [round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in z]
def run(h):
    if h!='old':
        (here/f'Y-sma{h}.cir').write_text(circuit(h))
    with tempfile.TemporaryDirectory() as td:
        simulate.here=Path(td)
        (simulate.here/'Y.cir').write_text(circuit(h))
        jobs=[(h,tag,opt,(1,50,0)) for tag,opt in [
            ('nom',{}),('fine',dict(step=2)),('long',dict(long=1)),
            ('term48',dict(Rscope=48)),('term52',dict(Rscope=52)),
            ('slow',dict(Bf=50,Cjc='2.3p',Cje='4p',Tf='40p',Tr='6n',Rb=18)),
            ('fast',dict(Bf=300,Cjc='.8p',Cje='1.2p',Tf='15p',Tr='1n',Rb=6)),
            ('dual',dict(dual=1))]]
        jobs.extend([(h,'line48',{},(1,48,0)),(h,'line52',{},(1,52,0)),(h,'scope2p',{},(1,50,2))])
        with ThreadPoolExecutor(4) as pool,(here/f'linked{h}.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('model case peak_mV width_ns fall_ns recovery_ns reverse_mV positive_mV peakTime_ns'.split()+[f'{k}_{a}_{b}' for a,b in [(10,15),(15,50),(50,100),(100,130),(130,500),(500,1450)] for k in ('min_mV','min_ns','max_mV','max_ns')])
            for row in pool.map(trial,jobs):w.writerow(row);f.flush()
if __name__=='__main__':
    for h in sys.argv[1:]:run(h)
