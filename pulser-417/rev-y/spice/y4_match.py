from y3_fields import *
from itertools import product
d=dst.parent/'Y4'
def sweep(job):
    a,b,r,c=job
    p=list(std)
    p[3],p[5],p[7],p[8]=a,b,r,c
    s=light(net(p,3,block=(dst/'relief.inc').read_text()))
    t,y,*_=probe((25,'nom',50,'gear'),25,s,False,'wave')
    u=t-t[y.argmin()]
    return [*job,*metrics(t,y,True),max(abs(y[u>=25]-y[0]))]
if __name__=='__main__':
    jobs=list(product([22,24,27,30,33],[20,24,27,30,33],[2.2,6.8,15],[680,1500,3300]))
    batch('../Y4/sweep.csv',sweep,jobs,'L2 R14 R13 C7 '+fields+' tail')
