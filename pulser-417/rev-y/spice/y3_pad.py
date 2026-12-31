from y3_stress import *
def alternatives():
    for h,r,d,x,m,dam,c in [(18,4.7,24,1000,30,150,82),(22,3.3,24,1000,30,150,82),(18,2.2,27,1000,27,100,91)]:
        for r2 in (330,):
            for pz,cap in [(15,4700),(22,4700),(10,2200),(15,2200),(22,2200),(10,10000)]:
                yield h,c,r,d,x,m,dam,pz,cap,r2,330,100,100,47
if __name__=='__main__':
    choices[:]=list(alternatives())
    jobs=[(j,z,t,q,b,v,3,5) for j in range(len(choices)) for z,t,q,b,v in [(50,25,'nom','nom',0),(52,0,'nom','nom',0),(50,70,'slow','fabHighZ',2.5375),(50,0,'fast','fabLowZ',2.4625)]]
    jobs.extend((j,52,0,'nom','nom',0,3,10) for j in range(len(choices)))
    batch('../Y3/pad.csv',explore,jobs,'n Z0 t q board rail length pF '+fields+' tail drives')
