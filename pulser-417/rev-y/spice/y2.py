"""Rev Y2 absolute threshold and baseline-relative tail tests, run from rev-y."""
from fab import component_delta, local, out as previous, deck, probe, csv, np, re, ThreadPoolExecutor, sys, os
from pathlib import Path
from functools import lru_cache
out = Path(__file__).resolve().parents[1]/'timing/Y2'
out.mkdir(exist_ok=True)
# R7 kohm, C7 nF (0=jumper), PZ resistance across C10 kohm, R6, R9, L2 resistor, C9,C10,C12 pF
ref=(5.6,4.7,0,75,4.7,22,2.2,39,4.7)
start=(100,100,0,75,4.7,22,2.2,39,4.7)
@lru_cache(None)
def em(label):
    if label=='nom':return deck
    block=(previous/(label+'.inc')).read_text()
    src=deck.split('* 50 ohm S fit')[0]+block+'Tcable'+deck.split('Tcable')[1]
    return local(src,'local0' if label=='fabHighZ' else 'local1')


def build(p,length,number=-1,board='nom',rail=0):
    r7,c7,pz,r6,r9,r2,c9,c10,c12=p[:9]
    delay,cap,rc,bleed,nh,series,gain=p[9:16] or (750,0,0,0,68,0,560)
    src=component_delta(em(board),number)
    def scale(key,old,new,unit='',offset=False):
        nonlocal src
        def val(m):
            x=float(m[2])
            return m[1]+str((x-old+new) if offset else x*(new/old))+unit
        src,n=re.subn(r'(?m)^('+key+r' \S+ \S+ )([.0-9eE+-]+)'+unit+'$',val,src)
        assert n==1,key
    for k,o,v in [('R7',10000,1000*r7),('R6',75,r6),('R9',4.7,r9),('R_L2',22,r2)]:
        scale(k,o,v)
    for k,o,v in [('C9',2.2,c9),('C10',39,c10),('C12',4.7,c12)]:
        scale(k,o,v,'p',k!='C10')
    scale('R2',750,delay)
    scale('R11',560,gain)
    if nh!=68:
        from short5 import component
        inc,l=component(nh)
        frac=float(re.search(r'(?m)^L1 ac sk0 (\S+)n',src)[1])/float(re.search(r'(?m)^L1 ac sk0 (\S+)n',deck)[1])
        inc=re.sub(r'(?m)^L1 ac sk0 (\S+)n',f'L1 ac sk0 {l*frac}n',inc)
        src=src.split('L1 ac sk0')[0]+inc+'Lpad5'+src.split('Lpad5')[1]
    if cap:src=src.replace('LC10 post',f'C14 post vp {cap}p\nLC10 post')
    if rc:src=src.replace('Lpad5 mid',f'R10 ac mid {rc}\nLpad5 mid')
    if bleed:src=src.replace('R3 out',f'Rbleed match out {bleed}\nR3 out')
    if series:src=src.replace('RC7 lC7 rC7 0.1',f'RC7 lC7 rC7 {series+.1}')
    if c7:
        scale('C7',4.7,c7,'n')
    else:
        src=re.sub(r'(?m)^C7 rC7 out .*$', 'Rjump rC7 out .001',src)
    if pz:
        src=src.replace('LC10 post',f'Rpz post ac {pz}k\nLC10 post')
    if len(p)>16:
        lsh,lser=p[16:18]
        if lsh:src=src.replace('R6 match vp',f'Lsh match shim {lsh}n\nR6 shim vp')
        if lser:src=src.replace('LC7 match lC7 0.6n',f'LC7 match lC7 {lser+.6}n')
    if length:
        src=re.sub(r'(?m)^Tcable .*$',f'Tcable jack vp front vp Z0=50 TD={length*5.054001442396243e-9}',src)
    else:
        src=re.sub(r'(?m)^Tcable .*$', 'Rdirect jack front .001',src)
    if rail:
        assert number<0
        src=src.replace('min(2.5,',f'min({rail},').replace('PULSE(2.5 ',f'PULSE({rail} ')
    return src


def wave(p,length=1,z=50,t=25,q='nom',number=-1,board='nom',rail=0,step=10,method='gear',quick=False):
    src=build(p,length,number,board,rail)
    return probe((t,q,z,method),step,src,quick,'wave')[:2]


def metrics(t,v,quick=False):
    j=v.argmin()
    u=t-t[j]
    y=v-v[0]
    halves=np.flatnonzero(np.diff(y<y[j]/2))
    def at(i):
        return t[i]+(t[i+1]-t[i])*(y[j]/2-y[i])/(y[i+1]-y[i])
    width=at(halves[halves>=j][0])-at(halves[halves<j][-1])
    below=v<-10
    hits=np.count_nonzero(below[1:]&~below[:-1])
    reset=j+np.flatnonzero(~below[j:])[0]
    idx=np.flatnonzero((v[1:-1]<=v[:-2])&(v[1:-1]<v[2:]))+1
    low=min(v[idx[idx>reset]],default=v[-1])
    vals=[y[j],width,v[0],v.max(),low,hits]
    if not quick:
        assert u[-1]>=120 and np.isfinite(v).all()
        mask=(u>=25)&(u<=120)
        vals.extend([*np.interp([25,100],u,y),max(abs(y[mask])),max(abs(v[mask])),max(abs(y[(u>=70)&(u<=120)]))])
    return np.round(vals,7)


def scan(job):
    p,l,z,t=job
    return [*p,l,z,t,*metrics(*wave(p,l,z,t,quick=True),True)]


def batch(file,fn,jobs,header):
    with ThreadPoolExecutor(int(os.getenv('STABLE_WORKERS','7'))) as pool,(out/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for i,r in enumerate(pool.map(fn,jobs)):
            w.writerow(r)
            f.flush()
            if i%25==0:print(file,i,flush=True)


knobs='R7k C7n PZk R6 R9 L2 C9p C10p C12p '
fields='peak_mV width_ns dc_mV pos_mV low_mV hits'
if __name__=='__main__':
    choices=[ref,start,(47,0,*start[2:]),(47,100,47,*start[3:]),(100,100,100,*start[3:]),
             *[(100,100,0,*values) for values in [(56,1,18,2.2,39,4.7),(51,1,15,2.2,39,4.7),
              (51,1,10,2.2,39,4.7),(51,1,15,1,43,4.7),(51,1,15,1,39,6.8),(51,1,15,1,39,2.2)]]]
    batch('scan.csv',scan,[(p,l,z,t) for p in choices for l,z,t in [(1,50,25),(.5,48,0),(1,48,0),(1.5,50,25)]],
          knobs+'length Z0 temp '+fields)
