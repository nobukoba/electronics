"""Rev W. Run from spice with same TI_MODELS and NGSPICE as sim.py."""
import sim
from sim import *
from concurrent.futures import ProcessPoolExecutor
original=sim.s
def solve(row):
    name,r7,r9,l2,kind,er,mhz,pkg,leak,ps=row
    em=base.parent/'em'
    # Diagonal Maxwell elements and pair capacitance
    pin,drv,both=np.loadtxt(em/'cap.csv',delimiter=',',skiprows=1,usecols=5)[-3:]
    cm=(pin+drv-both)/2
    table=np.loadtxt(em/(kind+'.csv'),delimiter=',',skiprows=1)
    z,td=table[(table[:,0]==.005)&(table[:,3]==er)][0,-2:]
    length=4.4 if kind=='shared' else 4.8
    # Coilcraft Document 158: bracket skin loss with fixed-frequency values.
    loss=.46+.00015*np.sqrt(mhz*1e6)
    net=original.replace('Rloss coil mid 2.86',f'Rloss coil mid {loss}').replace('Cpar ac mid 0.095p','Cpar ac hp 0.056p\nRhp hp mid 40')
    if name.endswith('mount'):
        net=net.replace('0.056p','0.095p')
    net=net.replace('Cpin pin vp .55p',f'Cpin pin vp {pin-cm}p\nCmut pin post {cm}p\nIextra pin 0 {leak}u').replace('post vp 0.75p',f'post vp {drv-cm}p').replace('drv pin 1n',f'drv pin {pkg}n')
    net=re.sub(r'Tpad .*',f'Tpad bstart vp bend vp Z0={z} TD={td*length}p',net)
    v=nom.copy()
    v[0],v[4],v[-2]=l2,r9,r7
    sim.s=net
    if name in ('W','fast') and er==4.3 and kind=='shared' and mhz==250 and pkg==1 and leak==0:
        (base/(name+'-em.cir')).write_text(net.replace('pin vp 22000',f'pin vp {r7}').replace('pad9 post 18',f'pad9 post {r9}').replace('pad5 match 10',f'pad5 match {l2}').replace('10p 1u',f'{ps}p 160n'))
    data=test(('longEM'+name if name in ('W','fast') else name,ps,160,.003,v))
    return [*row,z,td*length,cm,loss,*data[15:29]]
if __name__=='__main__':
    jobs=[]
    for name,r7,r9,l2 in [('W',22000,18,10),('fast',150000,7.5,1)]:
        for k,(kind,er,mhz,pkg,leak) in enumerate([('shared',4.3,250,1,0),('field',4.3,250,1,0),('shared',4,250,1,0),('shared',4.6,250,1,0),('shared',4.3,100,1,0),('shared',4.3,500,1,0),('shared',4.3,250,.5,0),('shared',4.3,250,2,0),('shared',4.3,250,1,.5),('shared',4.3,250,1,-.5)]):
            jobs.append((name if not k else name+str(k),r7,r9,l2,kind,er,mhz,pkg,leak,10))
    for r in (jobs[0],jobs[10]):
        jobs.append((r[0]+'fine',*r[1:-1],2))
        jobs.append((r[0]+'mount',*r[1:]))
    with ProcessPoolExecutor(4) as pool,(base/'em-summary.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case R7 R9 L2 launch er skin_MHz pkg_nH extra_uA step_ps Zohm td_ps Cm_pF Rloss reached_ns peak_abs_mV width_ns edge_ns recovery_ns reverse_mV rebound_mV U3_mA min20 max20 min50 max50 min100 max100'.split())
        for row in pool.map(solve,jobs):
            w.writerow(row);f.flush()
            assert row[14]>=159.99,row
