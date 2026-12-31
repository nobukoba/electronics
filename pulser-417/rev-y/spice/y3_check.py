import y3_fields as f
from y3_fields import *
def test(job):
    j,pz,cap,r6,delay,rr=job
    _,l,z,t,q,i,b,v,_,r=cases[j]
    s=net((18,91,2.2,27,r6,27,100,pz,cap,delay,330,rr,100,47),l,i,b,v,(dst/'0.25.inc').read_text())
    tm,y,g,rail=probe((t,q,z,'gear'),10,s.replace('160n','84n'),False,'wave')
    u=tm-tm[y.argmin()]
    return [*job,*metrics(tm,y,True),max(abs(y[u>=25]-y[0]))]
plans=[(10,1500,2200,330,100),(10,1000,2200,330,100),(10,1500,2200,220,100),(10,1500,2200,270,100),(10,1500,2200,390,100),(10,1000,2200,220,100),(6.8,1500,2200,220,100),(10,1500,2200,330,220),(15,1500,2200,330,100),(10,1200,2200,270,150)]
if __name__=='__main__':batch('../Y3/recheck.csv',test,[(j,*p) for p in plans for j in (9,45,52,95,82,91,53)],'idx pz cap R6 R2 R7 '+fields+' tail')
