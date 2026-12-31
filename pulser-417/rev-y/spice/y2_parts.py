from y2 import *
header=knobs+'R2 C14 R10 bleed nH series R11 length Z0 temp '+fields
def design(a=750,b=0,c=0,d=0,e=68,f=0,g=560,base=start):
    return (*base,a,b,c,d,e,f,g)
def variants():
    for r in (120,220,330,470,560,1000,1500,2200):yield design(a=r)
    for b in (4.7,10,22,47):yield design(b=b)
    for c in (47,100,220,470):yield design(c=c)
    for r in (330,750,1000,1500,2200):yield design(g=r)
    for nh in (33,47,56,75,82):yield design(e=nh)
    for r in (10,22,33,47):
        yield design(f=r,base=(100,0,0,51,1,10,1,56,4.7))
    for c in (.1,.22,.47,1,2.2,10):
        yield design(base=(100,c,0,*start[3:]))
def tests(ps):
    for p in ps:
        for l,z,t in [(1,50,25),(.5,48,0),(1,48,0),(3,52,70)]:
            yield p,l,z,t
if __name__=='__main__':
    batch('parts.csv',scan,tests(variants()),header)

def pzchoices():
    for r in (2.2,4.7,8.2):
        for c in (1.,2.2,4.7):
            yield design(d=r,base=(100,c,0,*start[3:]))
    for r6,r9,damp,c9,c10,c12,nh in [(56,4.7,22,1,47,3.9,56),(51,4.7,22,1,47,2.2,47),(51,4.7,22,1,56,1,47),(56,4.7,22,1,47,1,47),(51,4.7,22,1,47,1,39)]:
        yield design(d=4.7,e=nh,base=(100,1.5,0,r6,r9,damp,c9,c10,c12))

if __name__=='__main__':batch('pz.csv',scan,tests(pzchoices()),header)
