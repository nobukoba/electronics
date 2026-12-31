from y2_full import *
def reactive():
    for k,(r,nh,c10) in enumerate([(51,47,47),(51,56,56),(56,47,51)]):
        for i,(sh,ser) in enumerate([(6.8,0),(12,0),(18,0),(0,6.8),(0,12),(0,18)]):
            yield f're{k}-{i}',(*design(e=nh,base=(100,100,0,r,4.7,22,.001,c10,.001)),sh,ser)

def fast(item):
    name,p,l,z,t=item
    # 3 m puts the return at ~30 ns. Simulate 85 ns for screening.
    from thermal import probe
    src=build(p,l).replace('160n','85n')
    tm,v,*_=probe((t,'nom',z,'gear'),10,src,True,'wave')
    u=tm-tm[v.argmin()]
    y=v-v[0]
    m=(u>=25)&(u<=47)
    assert max(u)>47
    return [name,l,z,t,*metrics(tm,v,True),round(y[m].min(),5),round(y[m].max(),5)]
def check(file,ps):
    batch(file,fast,[(n,p,l,z,t) for n,p in ps for l,z,t in [(3,50,25),(.5,48,0)]],
          'name length Z0 temp '+fields+' tail_min tail_max')
if __name__=='__main__':check('react.csv',reactive())
