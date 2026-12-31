from y2_parts import *
def full(job):
    name,p,l,z,t,q,i,board,rail,step=job
    tm,v=wave(p,l,z,t,q,i,board,rail,step)
    u=tm-tm[v.argmin()]
    m=(u>=25)&(u<=120)
    a=v-v[0]
    return [name,l,z,t,q,i,board,rail,step,*metrics(tm,v),round(float(u[m][abs(a[m]).argmax()]),3)]
fh='name length Z0 temp Q1 mc board rail requested_ps '+fields+' v25 v100 tail absolute late worst_ns'
def choices():
    yield 'Y1F',ref
    yield 'A',start
    yield 'PZ',design(d=8.2,base=(100,2.2,0,*start[3:]))
    for j,p in enumerate(list(pzchoices())[9:]):yield 'b'+str(j),p
    for nh in (47,56,62):
        for r in (51,56):
            yield f'm{nh}r{r}',design(e=nh,base=(100,100,0,r,4.7,22,.001,51,.001))
def compare(ps):
    for name,p in ps:
        for l,z,t in [(1,50,25),(3,50,25),(.5,48,0),(3,52,70)]:
            yield name,p,l,z,t,'nom',-1,'nom',0,10
if __name__=='__main__':batch('late.csv',full,compare(choices()),fh)
