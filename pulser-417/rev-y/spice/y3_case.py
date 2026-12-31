from y3_fields import *
def verified(job):
    j,r13,cap,mesh=job
    _,l,z,t,q,i,b,v,step,r=cases[j]
    plan=(*std[:7],r13,*std[8:])
    src=net(plan,l,i,b,v,(dst/(mesh+'.inc')).read_text()).replace('Cinstrument front vp 5p',f'Cinstrument front vp {cap}p')
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    a=metrics(tm,y)
    on=g>rail/2
    return [*job,*a,sum(on[1:]&~on[:-1])]
if __name__=='__main__':
    if '--saved' not in sys.argv:
        import y3_fields
        work=dst/'relief'
        work.mkdir(exist_ok=True)
        y3_fields.dst=work
        inc=extract_grid('0.25')
        shutil.copy(work/'0.25.inc',dst/'relief.inc')
    jobs=[(j,10,5,'relief') for j in (9,45,52,82,95,97)]
    jobs.extend((j,6.8,5,h) for j in [9,10,11,45,52,97] for h in ['0.2','relief'])
    jobs.extend((j,12,10,h) for h in ['0.2','relief'] for j in (9,45,52,97))
    batch('../Y3/case.csv',verified,jobs,'idx R13 pF mesh '+fields+' v25 v100 tail absolute late drives')
