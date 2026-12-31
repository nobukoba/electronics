from y4_board import *
import itertools
def calc(job):
    j,p,c,r,cx,coil,method,step=job
    _,l,z,t,q,i,b,v,_,_=cases[j]
    s=active(l,i,b,v,(dst/'0.25.inc').read_text(),c=c)
    for name,scale in [('R11',r),('C2',cx),('C7',cx),('C10',cx),('L1',coil)]:
        s,n=re.subn('(?m)^('+name+r' \S+ \S+ )([0-9.]+)([np]?)$',lambda m:m[1]+str(float(m[2])*scale)+m[3],s)
        assert n==1,name
    s=s.replace('Cinstrument front vp 5p',f'Cinstrument front vp {p}p')
    tm,y,g,rail=probe((t,q,z,method),step,s,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    jobs=list(itertools.product([45,52,97],[5,10],[11.4,12.6],[.99,1.01],[.95,1.05],[.98,1.02],['trap'],[10]))
    jobs.extend((j,5,12,1,1,1,m,step) for j in [9,45,52,97] for m,step in [('trap',2),('gear',5)])
    batch('../Y4/board/stress.csv',calc,jobs,'idx pF C16 R11 caps coil method step '+fields+' v25 v100 tail absolute late drives')
