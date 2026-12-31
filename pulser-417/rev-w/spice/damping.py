import sim
from sim import *
from concurrent.futures import ProcessPoolExecutor
template=(base/'matrix.cir').read_text().replace('10p 160n','10p 1u')
def check(row):
    name,r9,l2,r12,rC9,r10,pkg,esl,cp,load,ps=row
    v=nom.copy();v[4]=r9;v[0]=l2
    net=template.replace('RC12 l12 c12 0.1',f'RC12 l12 c12 {r12}').replace('RC9 lC9 rC9 0.1',f'RC9 lC9 rC9 {rC9}').replace('drv pin 1n',f'drv pin {pkg}n').replace(' 0.6n',f' {esl}n').replace('hp 0.056p',f'hp {cp}p').replace('front vp 50',f'front vp {load}')
    if rC9>1 and name[0] in 'ABCDEF':net=net.replace('LC9 match lC9', 'Lseries match extra 0.4n\nLC9 extra lC9')
    if r10:net=net.replace('L1 ac',f'R10 ac mid {r10}\nL1 ac')
    sim.s=net
    obs=[]
    def metrics(t,a):
        j=np.argmax(a);q=a[:j+1]
        for thr in (25,50):obs.append(int(np.sum((q[:-1]<thr)&(q[1:]>=thr))))
        x=np.arange(-6,5,.002);b=np.interp(x,t-t[j],a)
        k=1-np.exp(-2*np.pi*.002)
        for i in range(1,len(b)):b[i]=b[i-1]+k*(b[i]-b[i-1])
        q=b[:np.argmax(b)+1]
        obs.extend([max(np.maximum.accumulate(q)-q),b.max()])
    result=test((name,ps,90,.003,v),metrics)
    return [*row,*result[15:25],*obs]
def sweep(filename,rows):
    with ProcessPoolExecutor(4) as pool,(base/filename).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case R9 L2 C12_ESR C9_ESR R10 pkg_nH ESL_nH Cpar_pF load step_ps reached_ns depth_mV width_ns fall_ns recovery_ns reverse_mV rebound_mV U3_mA min20 max20 neg25 neg50 reverse1GHz depth1GHz'.split())
        for row in pool.map(check,rows):
            w.writerow(row);f.flush()
if __name__=='__main__':
    designs=[('W',18,10,.1,.1,0),('swap',10,18,.1,.1,0)]
    designs += [(f'rc{r}_{c}',18,10,r,c,0) for r,c in [(33,.1),(100,.1),(220,.1),(.1,4.7),(.1,10),(.1,22),(47,10),(100,22)]]
    designs += [(f'damp{r}',18,10,.1,.1,r) for r in [470,1000,2200]]
    designs += [(f'mix{r}',10,18,r,10,0) for r in (.1,47,100)]
    sweep('damping.csv',[(*d,1,.6,.056,50,10) for d in designs])
