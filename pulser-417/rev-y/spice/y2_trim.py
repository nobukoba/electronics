from y2_search import *
def trim():
    for j,(nh,r6,r9,dam,c10) in enumerate([(56,56,3.9,22,56),(47,56,4.7,22,51),(47,56,3.3,22,47),
                                          (56,56,2.2,22,51),(47,56,5.6,20,51)]):
        for k,(delay,gain,pz,bleed) in enumerate([(330,560,0,0),(390,620,0,0),(470,680,0,0),
             (330,560,0,8.2),(390,620,0,8.2),(470,680,0,8.2),(330,560,100,0),(390,560,0,0)]):
            yield f't{j}-{k}',design(a=delay,e=nh,g=gain,d=bleed,base=(100,1 if bleed else 100,pz,r6,r9,dam,.001,c10,.001))
def tests6(ps):
    for n,p in ps:
        for l,z,t in [(.5,48,0),(1,50,25),(1,48,0),(1.5,52,70),(.5,52,70),(1.5,48,0)]:
            yield n,p,l,z,t
if __name__=='__main__':batch('trim.csv',short,tests6(trim()),'name length Z0 temp '+fields)
