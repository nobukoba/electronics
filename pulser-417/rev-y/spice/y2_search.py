from y2_react import *
def tryouts():
    for j,(nh,r6,r9,dam,c10) in enumerate([(47,56,4.7,22,51),(56,51,3.3,22,56),(47,51,4.7,20,56),(56,56,4.7,22,56),(47,51,4.7,22,56)]):
        for k,(delay,gain) in enumerate([(330,560),(560,560),(1000,560),(1200,560),(750,680),(750,750),(750,820),(750,470)]):
            yield f'v{j}-{k}',design(a=delay,e=nh,g=gain,base=(100,100,0,r6,r9,dam,.001,c10,.001))
def test4(ps):
    for n,p in ps:
        for l,z,t in [(.5,48,0),(1,50,25),(1,48,0),(1.5,52,70)]:
            yield n,p,l,z,t
def short(job):
    n,p,l,z,t=job
    return [n,l,z,t,*metrics(*wave(p,l,z,t,quick=True),True)]
if __name__=='__main__':batch('short.csv',short,test4(tryouts()),'name length Z0 temp '+fields)
