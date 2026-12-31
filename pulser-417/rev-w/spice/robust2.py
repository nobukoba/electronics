from damping import *
if __name__=='__main__':

    designs=[('D',18,7.5,.1,10.1,0),('E',15,10,.1,15.1,0),('F',12,13,.1,15.1,0)]
    rows=[]
    for i,(p,l,c,z) in enumerate([(1,.6,.056,50),(.5,.6,.056,50),(2,.6,.056,50),(1,.35,.056,50),(1,.9,.056,50),(1,.6,.095,50),(.5,.35,.095,48),(2,.9,.095,52)]):
        for name,*d in designs:rows.append((name+str(i),*d,p,l,c,z,10))
    sweep('robust2.csv',rows)
