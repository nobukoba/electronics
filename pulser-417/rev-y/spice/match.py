from receiver_stress import *
import receiver_test as rx
out=dest.parent/'match'
out.mkdir(exist_ok=True)
def screen(p):
    a,b,c,d,e,f,*opts=p
    r,z=opts or (50,50)
    net=circuit.replace("L1 ac coil",f"R10 ac mid {d}\nL1 ac coil") if d else circuit
    for step in [10,5,2]:
        res=run(('match',dict(Rscope=r,R9=a,R_L2=b,R6=c,C9=f"{e}p",C10=f"{f}p",step=step)),line=(1,z,2),netlist=net,preview=True)
        if res is not None:break
    if res is None:return [*p,'failed']
    m,t,v=res;t-=t[v.argmin()]
    ev=events(t,v,10)
    mask=(t>=10.5)&(t<60)
    tail=v[mask]
    return [*p,*np.round([*m[:7],len(ev)-1,min(tail),max(np.maximum.accumulate(tail)-tail),t[mask][tail.argmin()]],3)]
def search(jobs,name):
    with ThreadPoolExecutor(8) as pool,(out/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(('R9 L2 R6 R10 C9 C10 '+('Rterm Z0 ' if len(jobs[0])==8 else '')+'depth width fall recovery pre positive QmA extra min10p5 drop tmin').split())
        for row in pool.map(screen,jobs):w.writerow(row);fp.flush()
if __name__=='__main__':
    search([(a,b,c,d,6.8,27) for a,b in [(47,10),(39,18),(27,30),(15,43),(10,47),(2.2,56),(56,1)] for c,d in [(3900,0),(3900,470),(3900,180),(470,0),(150,0)]],'split')

    search([(a,b,c,0,6.8,27) for a,b,c in [(22,10,150),(10,10,100),(15,10,120),(33,10,220),(39,10,330),(18,15,150),(10,22,150),(22,1,100),(33,1,150),(47,1,330),(10,1,68),(15,1,82)]],'shunt')
    search([(a,10,c,0,e,f) for a,c in [(22,180),(24,200),(26,220),(27,220),(30,270),(32,330),(33,330),(35,390),(36,390),(39,470),(39,560),(43,820)] for e,f in [(6.8,27),(8.2,27),(6.8,30)]],'damp')
    search([(a,b,c,0,e,33) for a,b,c in [(22,10,150),(24,10,150),(15,18,150),(18,15,150),(27,10,180),(18,18,180),(30,10,220),(22,18,220),(33,10,220)] for e in (6.8,10)],'shape')
    search([(a,10,c,0,10,f) for a,c in [(15,100),(18,120),(20,130),(22,150)] for f in (33,36,39)],'lower')
