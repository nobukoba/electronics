from y3_15 import *
def capacitive(*args,**kwargs):
    return net(*args,**kwargs).replace('Cinstrument front vp 5p','Cinstrument front vp 10p')
def fine15(job):
    label,n=job
    _,l,z,t,q,i,b,v,_,_=cases[n]
    src=net(core.std,l,i,b,v,(dst/(label+'.inc')).read_text())
    tm,y,g,rail=probe((t,q,z,'gear'),2,src,False,'wave')
    return [label,n,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    core.block=(dst/'relief.inc').read_text()
    core.label='cells15'
    batch('../Y3/cells15.csv',core.run,[(j,5,bat,r) for j in (9,45) for bat,r in [(3.2,10),(2.8,25),(2.6,40),(2.4,60),(2.,90)]],'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+end+' fail025 fail050 fail100')
    batch('../Y3/time15.csv',fine15,list(product(['0.2','relief'],[45,52,97])),'mesh idx '+end)
    lim.net=capacitive
    batch('../Y3/cap15.csv',limits,list(product([45,52,97],[.95,1.05],[.95,1.05],[.95,1.05],[.98,1.02])),'idx C2 C10 C7 L1 '+end)
