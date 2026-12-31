from y3_stress import *
def shortlist():
    for x in (1000,1500,2200,4700):
        for pz,cap in [(6.8,1500),(10,1000)]:
            yield 18,91,2.2,27,x,27,100,pz,cap,330,330,150,100,47
if __name__=='__main__':
    choices[:]=list(shortlist())
    batch('../Y3/fine.csv',explore,[(n,50,25,'nom','nom',0,l,5) for n in range(8) for l in (1,3,2.5)]+[(n,52,0,'nom','nom',0,3,5) for n in range(8)]+[(n,52,0,'nom','nom',0,3,10) for n in range(8)],'n Z0 t q board rail length pF '+fields+' tail drives')
