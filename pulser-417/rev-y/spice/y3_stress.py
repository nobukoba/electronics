from y3_trials import *
choices=[
(18,82,1,24,1000,30,150,4.7,4700,330,750,100,100,47),
(18,82,1,24,1000,30,150,2.2,4700,330,750,100,100,47),
(18,82,1,24,1000,30,120,4.7,4700,330,750,100,100,47),
(22,82,1,24,1000,30,180,2.2,4700,330,680,100,100,47),
(22,82,1,24,1000,30,180,4.7,4700,330,680,100,100,47),
(22,82,1,24,1000,30,150,2.2,4700,330,680,100,100,47)]
def explore(job):
    n,z,t,q,b,v,l,cap=job
    s=net(choices[n],l,-1,b,v).replace('160n','83n').replace('Cinstrument front vp 5p',f'Cinstrument front vp {cap}p')
    tm,y,g,rail=probe((t,q,z,'gear'),10,s,False,'wave')
    u=tm-tm[y.argmin()]
    on=g>rail/2
    return [*job,*metrics(tm,y,True),max(abs(y[u>=25]-y[0])),sum(on[1:]&~on[:-1])]
def grid():
    for n in range(len(choices)):
        for z,t,q,b,v,l,cap in [(50,25,'nom','nom',0,3,5),(52,0,'nom','nom',0,3,5),(48,70,'nom','nom',0,3,5),
                             (50,70,'slow','fabHighZ',2.5375,3,5),(50,0,'fast','fabLowZ',2.4625,3,5),
                             (50,25,'nom','nom',0,3,10),(52,0,'nom','nom',0,3,10),
                             (50,25,'nom','nom',0,1,5),(48,0,'nom','nom',0,.5,5)]:
            yield n,z,t,q,b,v,l,cap
if __name__=='__main__':batch('../Y3/stress.csv',explore,grid(),'n Z0 t q board rail length pF '+fields+' tail drives')
