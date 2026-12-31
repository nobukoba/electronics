"""Illustrative receiver noise applied after ngspice. No detector statistics."""
from stable import selected5,out,folder,nom,trial,varied5,events,component,np,csv,sys,ThreadPoolExecutor
def bandlimited(seed,count,points,dt,band):
    # Unit ensemble RMS. Gaussian samples and rectangular low pass in GHz.
    rng=np.random.default_rng(seed)
    white=rng.standard_normal((count,points))
    stop=int(band*points*dt)
    assert 0<stop<points//2
    spec=np.fft.rfft(white,axis=1)
    spec[:,0]=0
    spec[:,stop+1:]=0
    return np.fft.irfft(spec,n=points,axis=1)*np.sqrt(points/(2*stop))
def crossing(t,y,level,hyst,ref):
    low=np.flatnonzero((y[:-1]>-level)&(y[1:]<=-level))
    reset=-level+hyst
    high=np.flatnonzero(((y[:-1]<reset)&(y[1:]>=reset))|((y[:-1]==reset)&(y[1:]>reset)))
    accepted=[]
    last=-1
    for j in low:
        if j<=last:continue
        accepted.append(t[j]+(t[j+1]-t[j])*(-level-y[j])/(y[j+1]-y[j]))
        n=np.searchsorted(high,j+1)
        if n==len(high):break
        last=high[n]
    delta=np.array(accepted)-ref
    primary=delta[np.abs(delta)<.25]
    return (len(primary)==0,np.any(delta<=-.25),len(accepted)>1,
            1000*primary[0] if len(primary) else np.nan)
def process(args):
    label,job,id=args
    deck=((out if label.startswith('grid') else folder)/(label+'.cir')).read_text()
    deck=deck.replace('wrdata samples','set numdgt=15\nwrdata samples')
    _,(_,t,v)=trial(job,deck=deck,capture=True)
    count=128
    ref=events(t,v,10)[0][0]
    # 40 ns from -10 to +30 ns relative to the clean trigger, 10 ps bins.
    dt=.01
    times=ref+np.arange(-1000,3000)*dt
    assert t[0]<=times[0] and t[-1]>=times[-1]
    clean=np.interp(times,t,v)
    noise=bandlimited(417000+id,count,8192,dt,.5)[:,:len(times)]
    rows=[]
    for rms in (.5,1,2):
        for level,hys in [(10,0),(10,2),(12,0),(15,0)]:
            baseline=events(t,v,level)[0][0]
            vals=np.array([crossing(times,clean+rms*n,level,hys,baseline) for n in noise])
            rows.append([label,job[2],count,rms,level,hys,*vals[:,:3].sum(0).astype(int),
                         round(np.nanstd(vals[:,3]),4),round(np.nanpercentile(abs(vals[:,3]),95),4)])
    return rows
def simulate(label,alt=False):
    component(68)
    jobs=[nom(label),*varied5(selected5,label)]
    if alt:
        from stable_alt import evaluate,c9
        jobs=[job for _,job,z,_ in evaluate(label,'p0',c9(2.2),None,True) if z==50]
    assert len(jobs)==37
    prefix='noise-alt-' if alt else 'noise-'
    with ThreadPoolExecutor(4) as pool,(out/(prefix+label+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('model case trials rms_mV level_abs_mV hyst_mV missing_primary early_hit multiple jitter_sd_ps abs95_ps'.split())
        for group in pool.map(process,[(label,j,i) for i,j in enumerate(jobs)]):
            w.writerows(group);fp.flush()
if __name__=='__main__':
    for label in sys.argv[1:]:simulate(label)
