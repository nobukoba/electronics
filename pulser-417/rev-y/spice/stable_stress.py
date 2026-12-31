"""Joint sensitivity, deterministic stress tests. No yield inference."""
from stable import *
from corners import cases
def combo(label):
    for j in varied5(selected5,label):
        for term,z in [(48,52),(52,48),(48,50),(52,50)]:
            p,k,tag,c,_,d,quick=j
            yield label,(p,k,tag,c,term,d,quick),z,10
def extremes(label):
    for tag,d in cases():
        if tag not in ('slow','fast','rail0','rail1','temp0','temp50','temp70'):continue
        p,k,_,c,r,params,quick=nom(label)
        yield label,(p,k,tag,c,r,{**params,**d},quick),50,10
    # 32 simultaneous passive extremes; polarity choices are deterministic.
    import itertools
    for u in itertools.product((-1,1),repeat=5):
        i,j,l,m,n=u
        p,k,_,c,r,params,quick=nom(label)
        tag='corner'+''.join('H' if x>0 else 'L' for x in u)
        pars=dict(R9=4.7*(1+i*.01),R_L2=22*(1+i*.01),R6=75*(1+j*.01),
                  R7=10000*(1+j*.01),C9=str(3.9+l*.25)+'p',C12=str(1+l*.25)+'p',
                  C10=str(39*(1+m*.05))+'p',L1=str(82*(1+n*.02))+'n',
                  Cpar=None,Rloss=None,board=1.)
        # varied5 normally delivers C12 relative to the original 1 pF.
        # trial() translates this offset to the selected 4.7 pF value.
        yield label,(p,k,tag,c,r,{**params,**pars},quick),50,10
if __name__=='__main__':
    for label in sys.argv[1:]:
        batch('limits-'+label,list(extremes(label)))
        batch('combined-'+label,list(combo(label)))
