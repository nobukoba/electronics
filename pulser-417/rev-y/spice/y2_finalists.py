from y2_full import *
def trials():
    for j,(l,r6,r9,dam,c9,c10,c12) in enumerate([
        (56,51,1,20,.001,56,.001),(56,51,1,20,1,56,1),(56,51,2.2,20,1,56,1),
        (56,51,1,22,1,56,1),(47,51,1,20,1,51,1),(47,51,1,20,.001,51,.001),
        (47,51,1,20,1,47,1),(47,51,1,20,.001,47,.001),
        (47,51,1,22,1,51,1),(56,51,1,20,1,51,1),
        (47,51,1,22,1,47,1),(47,51,1,20,.001,56,.001)]):
        yield str(j),design(a=330,d=8.2,e=l,base=(100,.68,0,r6,r9,dam,c9,c10,c12))
def limited(job):
    n,p,l,z,t=job
    tm,v,*_=probe((t,'nom',z,'gear'),10,build(p,l).replace('160n','84n'),True,'wave')
    j=v.argmin()
    u=tm-tm[j]
    a=v-v[0]
    assert u[-1]>46
    return [n,l,z,t,*metrics(tm,v,True),max(abs(a[u>=25]))]
def compare2(ps):
    for n,p in ps:
        for l,z,t in [(1,50,25),(3,52,70),(3,48,0),(.5,48,0),(1.5,52,70)]:
            yield n,p,l,z,t
if __name__=='__main__':batch('finalists.csv',limited,compare2(trials()),'name length Z0 temp '+fields+' since25')
