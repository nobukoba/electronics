from simulate import *
def cases():
    yield 'nom',{}
    yield 'fine',{'step':2}
    yield 'slow',dict(Bf=50,Cjc='2.3p',Cje='4p',Tf='40p',Tr='6n',Rb=18)
    yield 'fast',dict(Bf=300,Cjc='.8p',Cje='1.2p',Tf='15p',Tr='1n',Rb=6)
    yield 'minPar',dict(Lpkg='.5n',Lu='.5n',Ls='.3n',board=.75,Cpar='.045p')
    yield 'maxPar',dict(Lpkg='2n',Lu='2n',Ls='1n',board=1.25,Cpar='.095p')
    for temp in [0,50,70]:yield f"temp{temp}",dict(temp=temp)
    for z in (48,52):yield 'term'+str(z),{'Rscope':z}
    for i in range(2):
        k=(-1,1)[i]
        yield 'rail'+str(i),dict(vreg=2.5+k*.0375)
    rng=np.random.default_rng(417)
    for j in range(36):
        def u(a,b):return round(rng.uniform(a,b),6)
        def t(x,e):return u(x-e,x+e)
        v={k:t(x,x*.01) for k,x in dict(R11=560,R12=3900,R3=100000,R4=100000,R9=47,R_L2=10,R6=3900,R7=22000,R2=1000).items()}
        for k,x,e in [('C10',27,1.35),('C12',1,.25),('C9',6.8,.25),('C2',22,1.1)]:v[k]=str(t(x,e))+'p'
        v.update(L1=str(t(82,1.64))+'n',C7=str(t(4.7,.47))+'n',Cpar=str(u(.05,.095))+'p',Rloss=u(1.4,3.8),board=u(.8,1.2))
        for k in ['LC9','LC10','LC12','LC7','Ls','Lpkg','Lu']:
            v[k]=str(u(.35,.85) if k.startswith('LC') or k=='Ls' else u(.5,1.6))+'n'
        if j>=12:v.update(Bf=u(50,300),Tf=str(u(15,35))+'p',Tr=str(u(1,5))+'n',Cje=str(u(1.5,3))+'p',Cjc=str(u(.85,1.9))+'p',Rb=u(6,15),vreg=t(2.5,.0375),Rscope=t(50,1))
        yield f'mc{j:02}',v
if __name__=='__main__':
    tests=list(cases())
    fields=sorted(set().union(*(d.keys() for k,d in tests)))
    with ThreadPoolExecutor(5) as pool,(here/'corners.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case',*'peak_mV width_ns fall_ns recovery_ns reverse_mV positive_mV Q1_mA U3_mA collector_min_V base_max_V R11_mA late_min_mV'.split(),*fields])
        for (name,params),result in zip(tests,pool.map(run,tests)):
            assert result is not None,name
            w.writerow([name,*np.round(result,6),*[params.get(k,'') for k in fields]])
            f.flush()
