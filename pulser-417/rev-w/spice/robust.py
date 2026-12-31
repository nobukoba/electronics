from damping import *
if __name__=='__main__':
    designs=[('W',18,10,.1,.1,0),('A',8.2,18,.1,10.1,0),('B',6.8,18,.1,15.1,0),('C',5.1,18,.1,22.1,0)]
    rows=[]
    for i,(p,l,c,z) in enumerate([(1,.6,.056,50),(.5,.6,.056,50),(2,.6,.056,50),(1,.35,.056,50),(1,.9,.056,50),(1,.6,.095,50),(.5,.35,.095,48),(2,.9,.095,52)]):
        for name,*d in designs:rows.append((name+str(i),*d,p,l,c,z,10))
    sweep('robust.csv',rows)
