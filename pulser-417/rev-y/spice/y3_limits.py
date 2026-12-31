from y3_fields import *
from itertools import product
def limits(args):
    j,c2,c10,c7,coil=args
    _,l,z,t,q,i,b,v,_,r=cases[j]
    src=net(std,3,-1,b,v,(dst/'relief.inc').read_text())
    for name,factor in [('C2',c2),('C10',c10),('C7',c7),('L1',coil)]:
        src,n=re.subn('(?m)^('+name+r' \S+ \S+ )([0-9.]+)([np])$',lambda m:m[1]+str(float(m[2])*factor)+m[3],src)
        assert n==1,name
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    return [*args,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    batch('../Y3/limits.csv',limits,list(product([45,52,97],[.95,1.05],[.95,1.05],[.95,1.05],[.98,1.02])),'idx C2 C10 C7 L1 '+fields+' v25 v100 tail absolute late drives')
