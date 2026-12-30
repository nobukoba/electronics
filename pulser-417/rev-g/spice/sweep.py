from pathlib import Path
import numpy as np,sys,itertools
D=Path(__file__).resolve().parent
F=D.parents[1]/'rev-f/pmt/fit'
sys.path.insert(0,str(F))
import fit as f
f.D=D
t,v=np.loadtxt(F/'measured/pm4.csv',delimiter=',',skiprows=1).T
y=np.median(v[t<-2])-v
y*=100/y.max()
f.ref=f.measure(t,y)
f.goal=f.aligned(t,y,f.ref)
old=f.run([f.case(.1,560,51,82)],5)
f.src=(D/'rev-g.cir').read_text().split('.tran')[0]
def case(r5,r6,c9,c10,c11):
    return dict(R5=r5,R6=r6,C9=c9*1e-12,C10=c10*1e-12,C11=c11*1e-12)
if __name__=='__main__':
    variants=list(itertools.product([270,300,330,360,390,430,470],[47,51,56],[10,15,18,22,27,33,39,47],[3.9,4.7,5.1,5.6,6.2,6.8],[1,3.3,5.6,8.2,10,12,15]))
    a,tr=f.run([case(*x) for x in variants])
    idx=a[:,-1].argsort()
    f.save('search.csv','R5 R6 C9_pF C10_pF C11_pF '+f.fields,[list(variants[i])+list(a[i]) for i in idx])
    for i in idx[:7]:print(variants[i],a[i])
