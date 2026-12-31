from y3 import *
import random
rand=random.Random(41703)
values=[
[33,39,47,56,62,68],
[33,36,39,43,47,51,56,62,68,75,82,91,100,120,150],
[.1,1,1.5,2.2,3.3,4.7,6.8,8.2,10,12,15,18,20,22],
[6.8,8.2,10,12,13,15,16,18,20,22,24,27,30,33],
[0,51,56,62,68,75,82,91,100,110,120,130,150,180,220,270,330,470,680,1000],
[27,30,33,36,39,43,47,51,56,62,68,75,82,91,100,120,150,180,220],
[0,33,47,56,68,82,100,120,150,180,220,270,330,390,470,680,1000],
[1,2.2,3.3,4.7,5.6,6.8,8.2,10,12,15,18,22,27,33,39,47],
[100,150,220,330,470,560,680,820,1000,1500,2200,3300,4700,10000],
[330],[390,470,510,560,620,680,750,820,910,1000],[68,100,150,220,330],[0],[0]]
def loss(row):
    pk,w,dc,pos,low,hits,tail,neg,late=row[14:]
    return .16*abs(pk+800)+.48*max(0,abs(pk+800)-6)+.35*pos+max(0,pos-16)*.65+abs(w-3.4)*7+max(0,-low-2.1)*6+tail*2.4+max(0,-neg-2)
def safe(p):
    try:return scan(p)
    except (IndexError,RuntimeError):return [*p,*([999]*9)]
def optimize(phase=False):
    previous=np.loadtxt(dst/'sweep.csv',delimiter=',',skiprows=1)
    if phase:
        previous=np.loadtxt(dst/'opt.csv',delimiter=',',skiprows=1)
        values[0][:]=[12,15,18,22,27,33,39]
    pool=list(previous)
    seen={tuple(p[:14]) for p in pool}
    with ThreadPoolExecutor(12) as threads,(dst/('compact.csv' if phase else 'opt.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow((cols+' '+fields+' tail neg pos').split())
        for gen in range(16 if phase else 14):
            best=sorted(pool,key=lambda row:loss(row)+(abs(row[15]-3.4)*17 if phase else 0))
            jobs=[]
            while len(jobs)<144:
                p=list(best[int(rand.random()**2*min(len(pool),80))][:14])
                for _ in range(rand.randint(1,5)):
                    k=rand.choice([0,1,2,3,4,5,6,7,8,10,11])
                    opts=values[k]
                    if rand.random()<.48 or p[k] not in opts:p[k]=rand.choice(opts)
                    else:p[k]=opts[(opts.index(p[k])+rand.choice([-2,-1,1,2]))%len(opts)]
                if tuple(p) in seen:continue
                seen.add(tuple(p))
                jobs.append(tuple(float(e) for e in p))
            for a in threads.map(safe,jobs):w.writerow(a);pool.append(a)
            f.flush()
            print(gen,min(map(loss,pool)),flush=True)
if __name__=='__main__':optimize('--small' in sys.argv)
