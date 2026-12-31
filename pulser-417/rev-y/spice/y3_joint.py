from y3_15 import *
# Repeat the weakest of the 48 C/L combinations and add concurrent resistor errors.
def joint(job):
    pf,*signs=job
    _,_,z,t,q,i,b,v,_,_=cases[97]
    src=net(core.std,3,-1,b,v,(dst/'relief.inc').read_text()).replace('Cinstrument front vp 5p',f'Cinstrument front vp {pf}p')
    for name,factor in zip('C2 C7 C10 L1 R13 Rmid R_L2 R10 R9'.split(),[.95,.95,.95,.98,*signs]):
        src,n=re.subn('(?m)^('+name+r' \S+ \S+ )([0-9.]+)([np]?)$',lambda m:m[1]+str(float(m[2])*factor)+m[3],src)
        assert n==1,name
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    batch('../Y3/joint15.csv',joint,list(product([5,10],*[[.99,1.01]]*5)),'pF R13 R14 L2 R10 R9 '+end)
