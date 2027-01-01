"""Settle before disconnect. Include finite bandwidth sensitivity on the alternative paths."""
from study import deck,p
import concurrent.futures as cf, csv,math,bisect
def evaluate(case):
    from engine import run,vector
    name,j,bw=case
    s=deck(name,j,40,109,'open').replace('release=3m','release=105m')
    assert 'release=105m' in s
    if bw:
        for i in range(j):
            s=s.replace(f'Ebuf{i} z{i} 0 f{i} 0 1',f'Ebuf{i} zz{i} 0 f{i} 0 1\nRbw{i} zz{i} w{i} 1k\nCbw{i} w{i} 0 15.9155p ic=1.65\nEiso{i} z{i} 0 w{i} 0 1')
        s=s.replace('Rsw sw src 5','Rsw sw src 10')
    (p/(name+'.cir')).write_text(s,encoding='ascii')
    run(s)
    t=vector('time');v=vector('hv');i=vector('i(lp)');drv=vector('drv');kill=vector('kill')
    assert t[-1]>=.109-1e-10
    lo=bisect.bisect_left(t,.103);a=bisect.bisect_left(t,.1049);b=bisect.bisect_left(t,.105)
    def mean(f):
        return sum(.5*(f(k)+f(k-1))*(t[k]-t[k-1]) for k in range(a+1,b))/(t[b-1]-t[a])
    load=mean(lambda k:drv[k]*i[k])
    trip=next(((t[k]-.105)*1e6 for k in range(len(t)) if kill[k]>.5),-1)
    out=[name,mean(lambda k:v[k]),(max(v[lo:b])-min(v[lo:b]))*1000,math.sqrt(mean(lambda k:i[k]**2)),max(map(abs,i[a:b])),load,15*mean(lambda k:abs(i[k]))-load,max(v[b:]),trip]
    with (p/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('case Vbefore mVpp Ip_rms_A Ip_pk_A drive_W BTL_loss_proxy_W release_peak_V trip_delay_us'.split());w.writerow(out)
    print(out,flush=True)
if __name__=='__main__':
    with cf.ProcessPoolExecutor(5) as pool:list(pool.map(evaluate,[('Ghold',0,0),('H2hold',2,0),('H4hold',4,0),('H2iso',2,1),('H4iso',4,1)]))

