from y3_fields import *
def run4(job):
    test,j=job
    _,l,z,t,q,i,b,v,step,_=cases[j]
    s=net((*std[:7],15,*std[8:]),l,i,b,v,(dst/'relief.inc').read_text())
    if test.startswith('r'):s=re.sub('R7 pin vp .*','R7 pin vp '+test[1:],s)
    if test.startswith('c'):s=s.replace('R12 base vp',f'Cb base 0 {test[1:]}p\nR12 base vp')
    if test.startswith('b'):s=s.replace('R12 base vp 3900','R12 base vp '+test[1:])
    if test.startswith('m'):
        a,m,r,c=test[1:].split('-')
        p=list(std)
        p[3],p[5],p[7],p[8]=int(a),int(m),float(r),int(c)
        s=net(p,l,i,b,v,(dst/'relief.inc').read_text())
    tm,y,g,rail=probe((t,q,z,'gear'),10,s,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    variants='std r4700 r2200 r1000 r470 c1 c2.2 c4.7 c10 c22 b2200 b1500 b10000 m24-24-6.8-3300 m27-27-6.8-1500'.split()
    batch('../Y4/pulses.csv',run4,[(k,j) for k in variants for j in (45,9,97)],'test idx '+fields+' v25 v100 tail absolute late drives')
