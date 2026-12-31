from y4_local import *
from itertools import product
def trim(job):
    j,r,c,pf=job
    _,l,z,t,q,i,b,v,step,r9=cases[j]
    plan=(*std[:7],r,c,*std[9:])
    s=with_local(l,i,b,v,(dst/'0.25.inc').read_text(),plan)
    s=s.replace('Cinstrument front vp 5p',f'Cinstrument front vp {pf}p')
    tm,y,g,rail=probe((t,q,z,'trap'),10,s,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    jobs=list(product([9,45,52,97],[10,12,15,18],[1500,3300],[5,10]))
    batch('../Y4/board/trim.csv',trim,jobs,'idx R13 C7 pF '+fields+' v25 v100 tail absolute late drives')
