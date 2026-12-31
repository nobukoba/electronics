from y3_stress import *
def shortlist():
    for pz,cap in [(6.8,1000),(8.2,1000),(10,1000),(10,680),(15,470),(6.8,1500),(10,1500),(6.8,680)]:
        yield 18,91,2.2,27,1000,27,100,pz,cap,330,330,100,100,47

if __name__=='__main__':
    choices[:]=list(shortlist())
    batch('../Y3/fastpz.csv',explore,[(n,50,25,'nom','nom',0,l,5) for n in range(8) for l in (1,3,2.5)]+[(n,52,0,'nom','nom',0,3,5) for n in range(8)],'n Z0 t q board rail length pF '+fields+' tail drives')
