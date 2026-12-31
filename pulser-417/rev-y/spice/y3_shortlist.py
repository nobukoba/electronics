from y3_stress import *
def shortlist():
    for pz in (4.7,6.8,10,15):
        yield 18,91,2.2,27,1000,27,100,pz,4700,330,330,100,100,47
        yield 22,82,3.3,24,1000,30,150,pz,4700,330,330,100,100,47
if __name__=='__main__':
    choices[:]=list(shortlist())
    batch('../Y3/shortlist.csv',explore,[(n,50,25,'nom','nom',0,l,5) for n in range(8) for l in (1,3,2.5)]+[(n,52,0,'nom','nom',0,2.5,5) for n in range(8)],'n Z0 t q board rail length pF '+fields+' tail drives')
