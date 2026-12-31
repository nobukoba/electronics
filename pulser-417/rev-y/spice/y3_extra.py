from y3_fields import *
def detail(job):
    label,n,z,t,q,i,b,v,p,step,method=job
    block=(dst/(label+'.inc')).read_text()
    src=net(std,3,i,b,v,block).replace('Cinstrument front vp 5p',f'Cinstrument front vp {p}p')
    tm,y,g,rail=probe((t,q,z,method),step,src,False,'wave')
    a=metrics(tm,y)
    on=g>rail/2
    u=tm-tm[y.argmin()]
    if i<0 and step==2:
        sel=(u>=18)&(u<=42)
        np.savetxt(dst/f'check-{label}-{n}.csv',np.c_[u[sel],y[sel]],delimiter=',',header='ns,mV',comments='',fmt='%.7f')
    return [*job,*a,sum(on[1:]&~on[:-1])]
def extra():
    for label in ('0.2','0.25'):
        for n in (45,52,97):
            _,l,z,t,q,i,b,v,_,r=cases[n]
            for step,method in [(2,'gear'),(5,'trap')]:
                yield label,n,z,t,q,i,b,v,5,step,method
    for i in range(36):
        _,l,z,t,q,mc,b,v,step,r=cases[i+54]
        yield '0.2',i+54,50,t,q,mc,b,v,5,10,'gear'
    for t in (0,25,70):
        for z in (48,50,52):
            yield '0.25','extra',z,t,'nom',-1,'nom',0,10,10,'gear'
if __name__=='__main__':
    batch('../Y3/extra.csv',detail,extra(),'mesh idx Z0 temp Q1 mc local rail pF step method '+fields+' v25 v100 tail absolute late drives')
