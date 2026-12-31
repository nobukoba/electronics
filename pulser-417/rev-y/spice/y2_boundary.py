from y2_fields import *
def check(job):
    label,j,step,method=job
    _,l,z,t,q,i,b,v,_,r=cases[j]
    src=circuit(0,l,i,b,v,r)
    src=src.split('* 50 ohm S fit')[0]+(dst/(label+'.inc')).read_text()+'Tcable'+src.split('Tcable')[1]
    tm,y,g,rail=probe((t,q,z,method),step,src,False,'wave')
    a=metrics(tm,y)
    u=tm-tm[y.argmin()]
    mask=(u>=17)&(u<=38)
    if j==82:
        np.savetxt(dst/f'edge-{label}-{step}-{method}.csv',np.c_[u[mask],y[mask]],delimiter=',',header='ns,mV',comments='',fmt='%.7f')
    return [*job,*a]
if __name__=='__main__':
    batch('audit/boundary.csv',check,[(h,j,k,m) for h in ('0.2','0.25') for j in (82,52) for k,m in [(2,'gear'),(5,'trap')]],'grid idx step method '+fields+' v25 v100 tail absolute late')
