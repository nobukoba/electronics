from y3 import *
def trial(job):
    p,z,t,i=job
    s=net(p,3,i).replace('160n','81n')
    tm,y,g,v=probe((t,'nom',z,'gear'),10,s,False,'wave')
    a=metrics(tm,y,True)
    u=tm-tm[y.argmin()]
    on=g>v/2
    return [*p,z,t,i,*a,max(abs(y[u>=25]-y[0])),sum(on[1:]&~on[:-1])]
p0=(22,82,1,22,1000,30,120,2.2,3300,330,750,220,100,47)
p1=(22,100,1.5,24,0,27,100,1,680,330,680,100,100,47)
p2=(27,91,1.5,22,0,30,180,2.2,150,330,750,100,100,47)
def compare(ps):
    for p in ps:
        for z,t,i in [(50,25,-1),(52,0,-1),(48,70,-1),(52,0,28)]:yield p,z,t,i
header=cols+' Z0 temp mc '+fields+' tail drives'
if __name__=='__main__':
    batch('../Y3/trials.csv',trial,compare([(*p[:-1],ld) for p in (p0,p1,p2) for ld in (0,47,100)]),header)
