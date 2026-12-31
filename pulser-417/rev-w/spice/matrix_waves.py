"""Inject the reduced Maxwell matrix into the TI/Coilcraft Rev W transient."""
from concurrent.futures import ProcessPoolExecutor
import sim
from sim import *
nodes=['pin','post','ac','mid','match']
def simulate_case(case):
    label,index,config,step,mode=case
    raw=np.loadtxt(base.parent/'em/jlc-matrix.csv',delimiter=',',skiprows=1,usecols=range(7,12))
    matrix=raw[index*5:index*5+5]
    assert matrix.shape==(5,5) and np.allclose(matrix,matrix.T)
    lines=[]
    for i,n in enumerate(nodes):
        ref=matrix[i].sum() if mode=='full' else matrix[i,i]
        lines.append(f'Cpcb{i} {n} vp {ref:.10f}p')
        if mode=='full':
            for j in range(i):lines.append(f'Ccouple{i}{j} {n} {nodes[j]} {-matrix[i,j]:.10f}p')
    net=(base/'W-em.cir').read_text()
    net=re.sub('Cpin pin .*?Cstray post [^\n]+','\n'.join(lines),net,flags=re.S)
    assert 'Cpin ' not in net and 'Cpcb4' in net and 'Cmut ' not in net
    v=nom.copy()
    if config=='short':
        v[-2],v[4],v[0]=150000,6.8,1
    if config=='trim':v[4]=16
    if label=='nominal':
        (base/'matrix.cir').write_text(net)
    sim.s=net.replace('10p 160n','10p 1u')
    result=test((('longMx' if label in ('nominal','uncoated','short','diagonal') else 'Mx')+label,step,160,.003,v))
    return [*case,*result[15:29]]
if __name__=='__main__':
    cases=[(k,i,'W',10,'full') for i,k in enumerate(['nominal','uncoated','coarse','fine','wide'])]
    cases += [('diagonal',0,'W',10,'diag'),('short',0,'short',10,'full'),('timecheck',0,'W',2,'full'),('trim',0,'trim',10,'full')]
    cases.sort(key=lambda c:c[1])
    with ProcessPoolExecutor(3) as pool,(base/'matrix-waves.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case matrix circuit timestep_ps model reached_ns depth_mV width_ns fall_ns recovery_ns reverse_mV rebound_mV U3_mA min20 max20 min50 max50 min100 max100'.split())
        for row in pool.map(simulate_case,cases):
            w.writerow(row);f.flush()
            assert row[5]>159.99,row
