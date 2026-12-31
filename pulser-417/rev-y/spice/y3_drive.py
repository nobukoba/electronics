from y3_stress import *
def drives():
    for nh,c,d,m,rc,x in [(18,82,24,30,150,1000),(18,82,24,27,100,1000),(18,82,27,27,120,1000),(18,82,27,27,100,680),(22,82,24,27,100,1000),(22,82,27,27,120,1000)]:
        for r in (1,4.7,8.2,12):
            yield nh,c,r,d,x,m,rc,4.7,4700,330,390,100,100,47
if __name__=='__main__':
    choices[:]=list(drives())
    batch('../Y3/drive-test.csv',explore,[(j,50,25,'nom','nom',0,3,5) for j in range(len(choices))]+[(j,50,70,'slow','fabHighZ',2.5375,3,5) for j in range(len(choices))],'n Z0 t q board rail length pF '+fields+' tail drives')
