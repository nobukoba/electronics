"""PCB fabrication sensitivity, Rev Y1G. See FAB.md for assumptions."""
from concurrent.futures import ThreadPoolExecutor
import csv, os, re, sys
import numpy as np
from thermal import deck, folder, probe
from multi_fit import em, extract, synth, freq, touch
from short_check import varied5

out = folder/'fab'
out.mkdir(exist_ok=True)
mc = list(varied5((68,4.7,22,75,2.2,39,4.7,750,10000),'seven'))
assert len(mc)==36


def component_delta(src, number):
    # Reuse the same passive and active draws as Y1G. Replace the original
    # random board multiplier with a specific EM corner.
    if number < 0:
        return src
    d = mc[number][-2].copy()
    for k in ('board','Rloss','Cpar'):
        del d[k]
    d['C12'] = str(float(d['C12'][:-1])+3.7)+'p'
    l = float(re.search(r'(?m)^L1 ac sk0 (\S+)n',src)[1])
    d['L1'] = str(l*float(d['L1'][:-1])/82)+'n'
    for k,v in d.items():
        if k=='vreg':
            src = src.replace('min(2.5,',f'min({v},').replace('PULSE(2.5 ',f'PULSE({v} ')
            continue
        if k in ('Bf','Cjc','Cje','Tf','Tr','Rb'):
            src,n = re.subn(r'\b'+k+r'=\S+',k+'='+str(v),src)
        else:
            src,n = re.subn(r'(?m)^('+k+r' \S+ \S+ )\S+',lambda m:m[1]+str(v),src)
        assert n==1,k
    return src


def model(label):
    raw = np.load(em/(label+'.npz'))['raw']
    assert raw.shape[1]==51 and np.isfinite(raw).all() and 1019<raw[-1,0]<1020
    s = extract(raw,7,1020)
    early = extract(raw,7,760)
    inc,fit = synth(s,7)
    sig = lambda x: np.linalg.svd(x,compute_uv=False)[:,0]
    mx = lambda x: np.max(abs(x),axis=(1,2))
    assert max(sig(fit))<1.000001
    if label!='seven0.2':
        touch(label,s)
    np.savetxt(out/(label+'-fit.csv'),np.c_[freq,sig(s),sig(fit),mx(s-early),mx(s-fit),
               abs((s-fit)[:,1,0]),abs(s[:,1,0]),abs(s[:,0,0])],
               delimiter=',',fmt='%.9g',comments='',
               header='Hz,sigma_raw,sigma_fit,window_error,max_error,S21_error,S21_abs,S11_abs')
    prefix,old = deck.split('* 50 ohm S fit')
    tail = 'Tcable'+old.split('Tcable')[1]
    if label=='seven0.2':
        assert inc.strip()==('* 50 ohm S fit'+old.split('Tcable')[0]).strip()
    (out/(label+'.inc')).write_text(inc)
    return prefix+inc+tail


def local(src, key):
    if key=='none':
        return src
    with (em/'fab-local.csv').open() as f:
        cases = {r['case']:r for r in csv.DictReader(f) if float(r['h_mm'])==.05}
    row = cases[key]
    delta = float(row['C_pF'])-float(cases['nom']['C_pF'])
    # Coaxial return proxy for the CHANGE only in the centre PTH.
    # 0.2 nH/mm * length * log(return radius / barrel radius).
    dl = .2*float(row['board'])*np.log(.85/(.85+float(row['drill'])))
    for name,extra in [('CEM',delta),('LEM',dl)]:
        pattern = r'(?m)^('+name+r'\d+ \S+ \S+ )([0-9.eE+-]+)([pn])$'
        total = sum(float(v) for _,v,_ in re.findall(pattern,src))
        assert total+extra>0 and total>0
        src = re.sub(pattern,lambda m:m[1]+str(float(m[2])*(1+extra/total))+m[3],src)
    return src


def run(label,variant='Y1G'):
    base = model(label)
    key = {'seven0.2':'none','fabHighZ':'local0','fabLowZ':'local1'}[label]
    jobs = [(key,-1,t,q,z,'gear') for t in (0,25,70) for q in ('nom','slow','fast') for z in (50,52,48)]
    jobs += [(key,i,(0,25,70)[i%3],'nom',52,'gear') for i in range(36)]
    jobs += [(key,i,t,'nom',52,'trap') for i in (3,18) for t in (0,70)]
    if key!='none':
        jobs += [('none',-1,25,'nom',50,'gear')]
        opposite = 'local1' if key=='local0' else 'local0'
        jobs += [(opposite,-1,25,'nom',z,'gear') for z in (48,50,52)]
    if variant=='Y1F':
        jobs += [(key,i,(0,25,70)[i%3],'nom',48,'gear') for i in range(36)]
    sources = {k:local(base,k) for k in {j[0] for j in jobs}}
    def evaluate(j):
        k,i,*conditions = j
        src = component_delta(sources[k],i)
        if variant=='Y1F':
            src,n = re.subn(r'(?m)^R7 pin vp (\S+)',lambda m:'R7 pin vp '+str(float(m[1])*.56),src)
            assert n==1
        result = probe(conditions,circuit=src)
        return [label,k,i,*result]
    with (folder/'thermal.csv').open() as f:
        header = next(csv.reader(f))
    path = out/((variant+'-' if variant!='Y1G' else '')+label+'.csv')
    with ThreadPoolExecutor(int(os.getenv('STABLE_WORKERS','5'))) as pool,path.open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['EM','local','mc',*header,'dc_mV','amplitude_mV','FWHM_ns','low_after_reset_mV'])
        for n,row in enumerate(pool.map(evaluate,jobs)):
            w.writerow(row)
            f.flush()
            if n%10==0 or row[8:10]!=[1,1]:
                print(n,row[:10],row[-3:],flush=True)


if __name__=='__main__':
    for label in [s for s in sys.argv[1:] if not s.startswith('--')] or ['seven0.2','fabHighZ','fabLowZ']:
        for variant in (['Y1F'] if '--new' in sys.argv else ['Y1G','Y1F']):
            run(label,variant)
