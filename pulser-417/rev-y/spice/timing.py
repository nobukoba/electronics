from simulate import *
from corners import cases
base=(here/'Y-sma0.16.cir').read_text()
def evaluate(job):
    label,d=job
    m,t,v=run(('check',d),line=(1,50,0),netlist=base)
    t-=t[v.argmin()]
    idx=np.where((t>=0)&(t<45))[0]
    q=v[idx];drop=np.maximum.accumulate(q)-q
    cross=[np.sum((v[1:]<=-r)&(v[:-1]>-r))-1 for r in (2,5,10,20)]
    fields=[-m[0],*m[1:6],max(drop),t[idx[drop.argmax()]],min(v[(t>=15)&(t<=50)]),max(v[(t>=15)&(t<=50)]),*cross,*np.interp([8,10,12,15,20,30,100],t,v),m[6],m[7],m[8],max(v[(t>=50)&(t<130)]),min(v[(t>=50)&(t<130)]),v[-1]]
    if label.startswith('trace'):
        s=np.arange(-5,65,.01)
        np.savetxt(here/(label+'.csv'),np.c_[s,np.interp(s,t,v)],delimiter=',',header='ns,mV',comments='',fmt='%.7g')
    return [label,d.get('R2',1000),d.get('C2','22p'),d.get('R7',22000),*np.round(fields,6)]
def sweepfile(file,tests):
    with ThreadPoolExecutor(5) as pool,(here/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case R2 C2 R7 peak_mV width_ns fall_ns recovery_ns preReverse_mV positive_mV rebound_mV rebound_ns min15_50_mV max15_50_mV extra2 extra5 extra10 extra20 v8 v10 v12 v15 v20 v30 v100 Q1_mA U3_mA Vcmin max50_130 min50_130 final_mV'.split())
        for r in pool.map(evaluate,tests):
            w.writerow(r);f.flush()
            print(r[0],np.round(r[4:15],3),flush=True)
if __name__=='__main__':
    sweepfile('timing.csv',[(f'{r}-{c}-{b}',dict(R2=r,C2=c,R7=b)) for b in (22000,100000) for r,c in [(1000,'22p'),(220,'22p'),(270,'22p'),(330,'22p'),(390,'22p'),(470,'22p'),(560,'10p'),(560,'6.8p'),(680,'6.8p'),(1000,'3.9p')]])
