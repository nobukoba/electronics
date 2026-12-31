from y2_full import *
def circuit(rx,l,i,b,v,r=1.5):
    p=design(a=330,d=8.2,e=56,base=(100,.68,0,51,r,20,.001,56,.001))
    s=build(p,l,i,b,v)
    s,n=re.subn(r'(?m)^(?:L?C(?:9|12)|RC(?:9|12)) .*\n','',s)
    assert n==6
    rng=np.random.default_rng(i+417)
    def draw(a,f):
        return a if i<0 else a*rng.uniform(1-f,1+f)
    s=s.replace('Rbleed match out 8.2',f'LR13 match pz {draw(.5,.5)}n\nR13 pz out {draw(8.2,.01)}')
    assert 'R13 pz' in s
    if rx:
        s=s.replace('Tcable jack vp front vp','Tcable jack vp endline vp').replace('Cinstrument front vp',f'Lrx endline rx {draw(12,.05)}n\nRrxloss rx front 0.2\nRrx endline front {draw(49.9,.01)}\nCrx endline front .08p\nCinstrument front vp')
    return s
def result(job):
    rx,l,z,t,q,i,b,v,step,r=job
    s=circuit(rx,l,i,b,v,r)
    if i>=0:
        s=re.sub(r'(?m)^Rscope front vp .+$','Rscope front vp 50',s)
    tm,y,logic,rail=probe((t,q,z,'gear'),step,s,False,'wave')
    u=tm-tm[y.argmin()]
    m=(u>=25)&(u<=120)
    a=y-y[0]
    active=logic>rail/2
    drives=np.count_nonzero(active[1:]&~active[:-1])
    return [*job,*metrics(tm,y),round(float(u[m][abs(a[m]).argmax()]),3),drives]
head='rx length Z0 temp Q1 mc board rail requested_ps R9 '+fields+' v25 v100 tail absolute late worst_ns drives'

def matrix():
    for rx,r in [(0,1.5),(1,.68)]:
        for l in (.5,1,1.5,2,2.5,3):
            for z in (50,48,52):
                for t in (25,0,70):
                    yield rx,l,z,t,'nom',-1,'nom',0,10,r
        for i in range(36):
            yield rx,(.5,1,1.5,2,2.5,3)[i%6],(50,48,52)[(i//6+i)%3],(25,0,70)[(i//3+i)%3],'nom',i,('nom','fabLowZ','fabHighZ')[(i//12+i)%3],0,10,r
        for q in ('slow','fast','nom'):
            for b,t,v in [('fabLowZ',0,2.4625),('fabHighZ',70,2.5375)]:
                for l in (1,3):
                    yield rx,l,50,t,q,-1,b,v,10,r
        yield rx,1,50,25,'nom',-1,'nom',0,2,r
if __name__=='__main__':
    batch('rx.csv',result,[(rx,l,z,t,'nom',-1,'nom',0,10,r) for rx in (0,1) for r in (1.5,1,.1)
                          for l,z,t in [(1,50,25),(3,50,25),(.5,48,0)]],head)
    batch('validation.csv',result,matrix(),head)
