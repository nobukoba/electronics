"""Compare timing/bias only, with paired stress cases."""
from stable import *
def variant(label,r2,r7,full=False,ids=None):
    values=(*selected5[:7],r2,r7)
    p,k,t,c,r,params,quick=nom(label)
    name=f'{r2}_{r7}'
    yield label,(p,k,name,c,r,dict(R2=r2,R7=r7),quick),50,10
    for j in varied5(values,label,only=ids):
        p,k,tag,c,r,d,quick=j
        for term,z in ([(r,50),(48,52),(52,48)] if full else [(48,52),(52,48)]):
            yield label,(p,k,tag,c,term,d,quick),z,10
if __name__=='__main__':
    batch('tune',[task for r2 in (680,750,820,910,1000) for r7 in (6800,8200,10000,12000,15000)
                  for task in variant('seven',r2,r7,ids=[3,18,28,30])])
