from y3_fields import *
def verify(j):
    k,r6,r13,cap=j
    _,l,z,t,q,i,b,v,_,r=cases[k]
    plan=(*std[:4],r6,*std[5:7],r13,*std[8:])
    src=net(plan,l,i,b,v,(dst/'relief.inc').read_text()).replace('Cinstrument front vp 5p',f'Cinstrument front vp {cap}p')
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    return [*j,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    jobs=[(j,3300,p,10) for p in (15,18,22) for j in (9,45,52,53,95,97)]
    jobs.extend((j,2200,6.8,5) for j,c in enumerate(cases[:103]) if c[1]==1)
    batch('../Y3/load.csv',verify,jobs,'idx R6 R13 pF '+fields+' v25 v100 tail absolute late drives')
