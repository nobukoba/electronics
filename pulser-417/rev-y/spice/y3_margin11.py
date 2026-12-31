from y3_limits import *
import y3_limits as lim
def compare(job):
    j,r,p=job
    _,l,z,t,q,i,b,v,_,_=cases[j]
    src=net((*std[:7],r,*std[8:]),l,i,b,v,(dst/'relief.inc').read_text()).replace('Cinstrument front vp 5p',f'Cinstrument front vp {p}p')
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    end=fields+' v25 v100 tail absolute late drives'
    batch('../Y3/rtest.csv',compare,list(product([45,97,9,52],[11,12,13],[5,10])),'idx R13 pF '+end)
    lim.std=(*std[:7],11,*std[8:])
    batch('../Y3/limits11.csv',limits,list(product([45,52,97],[.95,1.05],[.95,1.05],[.95,1.05],[.98,1.02])),'idx C2 C10 C7 L1 '+end)
