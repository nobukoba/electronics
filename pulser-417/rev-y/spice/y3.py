"""Y3 on-board matching search. No external compensation."""
from y2_validate import *
from short5 import component
dst=out.parent/'Y3'
old=(out/'audit/0.2.inc').read_text()
default=(56,56,1.5,20,51,0,0,8.2,680,330,560,100,0,0)
cols='L C10 R9 L2 R6 mid R10 R13 C7 R2 R11 R7 C6n Ldamp'
def net(params,l=3,i=-1,b='nom',v=0,block=old):
    nh,c,r,d,x,m,dam,pz,c7,delay,gain,pk,ce,ld=params
    s=build(design(a=delay,d=pz,e=int(nh),g=gain,base=(pk,c7/1000,0,x or 1e9,r,d,.001,c,.001)),l,i,b,v)
    s=re.sub(r'(?m)^(?:L?C(?:9|12)|RC(?:9|12)) .*\n','',s)
    s=s.split('* 50 ohm S fit')[0]+block+'Tcable'+s.split('Tcable')[1]
    rng=np.random.default_rng(i+417)
    def val(a,f=.01):return a if i<0 else a*rng.uniform(1-f,1+f)
    if pz:
        s=s.replace(f'Rbleed match out {pz}',f'LR13 match pz {val(.5,.5)}n\nR13 pz out {val(pz)}')
    if m:s=s.replace('R6 match',f'Lmid mid md {val(.55,.45)}n\nRmid md vp {val(m)}\nR6 match')
    if dam:s=s.replace('Lpad5 mid',f'LR10 ac rx {val(.55,.45)}n\nR10 rx mid {val(dam)}\nLpad5 mid')
    if ce:s=s.replace('C6 en 0 1n',f'C6 en 0 {ce}n')
    if ld:s=s.replace('Lu bond outg',f'Rdrv rd outg {val(ld)}\nLu bond rd')
    return s
def logic():
    s=net(default).replace('160n','33n')
    t,y,g,v=probe((25,'nom',50,'gear'),10,s,False,'wave')
    grid=np.arange(13,30,.025)
    np.savetxt(dst/'drive.csv',np.c_[grid,np.interp(grid,t,g)*.001],delimiter=',',header='ns,V',fmt='%.7g',comments='')
@lru_cache(None)
def driver():
    a=np.loadtxt(dst/'drive.csv',delimiter=',',skiprows=1)
    return 'Vlogic logic 0 PWL(0 0\n'+'\n'.join(f'+ {x}n {y}' for x,y in a)+' )\n'
def light(s):
    s='Y3 PWL drive\nVpower vp 0 2.5\nLpkg drv pin 1n\n'+driver()+'Vs drv'+s.split('Vs drv')[1]
    s=re.sub('(?m)^XU3 .*\n|^\\.include .*\n','',s).replace('160n','79n')
    return s
def scan(p):
    t,y,*_=probe((25,'nom',50,'gear'),25,light(net(p)),False,'wave')
    u=t-t[y.argmin()]
    a=y-y[0]
    return [*p,*metrics(t,y,True),max(abs(a[u>=25])),min(y[u>=20]),max(y[u>=20])]
def initial():
    yield default
    for h in (39,56):
        for dam in (0,100,220,470):
            for m,r,x in [(0,20,51),(33,18,0),(39,12,0),(56,15,180),(68,15,130),(100,20,91)]:
                yield (h,47 if h==39 else 56,1.5,r,x,m,dam,8.2,680,330,560,100,0,0)
def save(name,jobs):
    jobs=list(jobs)
    for v in set(p[0] for p in jobs):component(v)
    batch('../Y3/'+name+'.csv',scan,jobs,cols+' '+fields+' tail neg pos')
if __name__=='__main__':
    logic()
    save('initial',initial())
