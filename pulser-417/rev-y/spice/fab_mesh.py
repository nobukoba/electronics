"""Y1F grid/window check, absolute thresholds, deterministic receive noise."""
from fab import out, folder, deck, component_delta, probe, csv, np, re, ThreadPoolExecutor
from stable_noise import bandlimited


def replay(job):
    label,mc,t,q,z = job
    block=(folder/(label+'.cir')).read_text().split('* 50 ohm S fit')[1].split('Tcable')[0]
    src=deck.split('* 50 ohm S fit')[0]+'* 50 ohm S fit'+block+'Tcable'+deck.split('Tcable')[1]
    src=component_delta(src,mc)
    src=re.sub(r'(?m)^R7 pin vp (\S+)',lambda m:'R7 pin vp '+str(float(m[1])*.56),src)
    time,v,_,_=probe((t,q,z,'gear'),5,src,True,'wave')
    grid=15+np.arange(8000)*.005
    clean=np.interp(grid,time,v)
    noise=bandlimited(417000+mc,128,8192,.005,.5)[:,:len(grid)]
    def count(w):
        return np.sum((w[...,1:]<-10)&(w[...,:-1]>=-10),axis=-1)
    tail=v[time>34]
    rows=[]
    for level in (10,12):
        for rms in (0,1,2):
            n=count(clean+noise*rms+(level-10))
            rows.append([*job,round(min(v),6),round(min(tail),6),int(count(v)),level,rms,
                         len(n),int(np.sum(n==0)),int(np.sum(n>1))])
    return rows


if __name__=='__main__':
    jobs=[(f'grid{h}_{win}',i,t,q,z) for h in (20,16) for win in (760,890,1020)
          for i,t,q,z in [(-1,25,'nom',50),(-1,0,'nom',48),(-1,70,'slow',52),
                          (28,25,'nom',52),(18,70,'nom',52)]]
    with ThreadPoolExecutor(3) as pool,(out/'mesh-noise.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('grid mc temp Q1 Z0 min_mV min_after34ns_mV raw_hits10 threshold_abs_mV rms_mV trials misses multiple'.split())
        for rows in pool.map(replay,jobs):
            w.writerows(rows)
            f.flush()
