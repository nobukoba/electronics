from receiver_stress import *
import receiver_test as rx
out=dest.parent/'multi'
out.mkdir(exist_ok=True)
def screen(p):
    a,b,c,d,e,f,*opts=p
    r,z=opts or (50,50)
    net=circuit.replace("L1 ac coil",f"R10 ac mid {d}\nL1 ac coil") if d else circuit
    for step in [10,5,2]:
        res=run(('match',dict(Rscope=r,R9=a,R_L2=b,R6=c,C9=f"{e}p",C10=f"{f}p",step=step)),line=(1,z,5),netlist=net,preview=True)
        if res is not None:break
    if res is None:return [*p,'failed']
    m,t,v=res;t-=t[v.argmin()]
    ev=events(t,v,10)
    mask=(t>=10.5)&(t<60)
    tail=v[mask]
    return [*p,*np.round([*m[:7],len(ev)-1,min(tail),max(np.maximum.accumulate(tail)-tail),t[mask][tail.argmin()]],3)]
def search(jobs,name):
    with ThreadPoolExecutor(5) as pool,(out/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(('R9 L2 R6 R10 C9 C10 '+('Rterm Z0 ' if len(jobs[0])==8 else '')+'depth width fall recovery pre positive QmA extra min10p5 drop tmin').split())
        for row in pool.map(screen,jobs):w.writerow(row);fp.flush()
if __name__=='__main__':
    search([(a,10,c,0,e,f) for a,c in [(10,82),(12,91),(15,100),(18,120),(20,130),(22,150)] for e in (4.7,10,15,22) for f in (33,36,39)],'sweep')
    search([(a,b,c,0,e,f) for a,b,c,f in [(18,10,100,39),(22,5.1,100,39),(15,12,100,39),(20,10,110,39),(20,10,100,39),(20,10,120,36),(22,10,120,39),(15,10,91,39),(16,10,91,39)] for e in [2.2,4.7,6.8,10]],'fine')
