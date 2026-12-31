from y3_fields import *
from itertools import product
def cb(job):
    c,g,r,j=job
    _,l,z,t,q,i,b,v,step,_=cases[j]
    p=(*std[:7],15,std[8],r,g,*std[11:])
    s=net(p,l,i,b,v,(dst/'relief.inc').read_text()).replace('R12 base vp',f'Cb base 0 {c}p\nR12 base vp')
    if '--alt' in sys.argv:
        for method in ('trap','gear'):
            try:
                tm,y,w,rail=probe((t,q,z,method),10,s.replace('reltol=0.003','reltol=0.002'),False,'wave')
                return [*job,*metrics(tm,y),sum(np.diff((w>rail/2).astype(int))==1),method]
            except RuntimeError:continue
        raise ValueError(job)
    if '--margin' in sys.argv:s=s.replace('reltol=0.003','reltol=0.003 trtol=7')
    tm,y,w,rail=probe((t,q,z,'gear'),10,s,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((w>rail/2).astype(int))==1)]
if __name__=='__main__':
    if '--alt' in sys.argv:
        batch('../Y4/alt.csv',cb,[(12,270,330,i) for i in range(103)],'Cb R11 R2 idx '+fields+' v25 v100 tail absolute late drives method')
        sys.exit()
    jobs=list(product([8.2,10,12],[220,270,330],[300,330,360],[45]))
    if '--margin' in sys.argv:
        batch('../Y4/margin.csv',cb,[(12,270,330,i) for i in range(103)],'Cb R11 R2 idx '+fields+' v25 v100 tail absolute late drives')
        sys.exit()
    if '--candidate' in sys.argv:
        batch('../Y4/candidate.csv',cb,[(10,270,330,i) for i in range(103)],'Cb R11 R2 idx '+fields+' v25 v100 tail absolute late drives')
        sys.exit()
    batch('../Y4/cb.csv',cb,jobs,'Cb R11 R2 idx '+fields+' v25 v100 tail absolute late drives')
