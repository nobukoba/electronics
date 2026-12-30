import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev-t/variants'))
from compare import *
here=Path(__file__).resolve().parent
rc=(5.1,22000,1,27,18,1,3.9)

rlc=t.chosen
root=here
import os,tempfile,shutil,subprocess
from pathlib import Path
def simulate(case):
    variant,v,layout,ps,battery,reg,L,C=case
    cable=int(layout!='direct')
    rb=15

    net=rcdeck(v[:7],battery,step=ps,vreg=reg,stray=.63).replace("Rev T","Rev U").replace('Rb cell raw 15',f'Rb cell raw {rb}')
    net=net.replace('Lpkg drv pin 1n',f'Lpkg drv pin {L}n').replace('Cpin pin vp .55p',f'Cpin pin vp {C}p')
    net=net.replace('XU3 drv','Vs drv sink 0\nXU3 sink').replace('v(diff) v(clk) v(inv) v(drv)','v(diff) i(Vs) v(vin) v(vp)')
    if variant=='RC':
        c=v[7] if len(v)>7 else 6.8
        net=net.replace('LC12 mid',f'L14 post la .6n\nR14 la lb .1\nC14 lb vp {c}p\nLC12 mid')
    if cable:
        table=np.loadtxt(root.parent/'em'/(layout+'.csv'),delimiter=',',skiprows=1)
        z,td=table[(table[:,0]==.005)&(table[:,3]==4.3)][0,-2:]
        length=4.8 if layout=='field' else 4.4
        line=f'''Cvia out vp 0.5p
Lvia out bstart 1.5n
Tpad bstart vp bend vp Z0={z} TD={td*length}p
Lcontact bend jack 0.5n
Ccontact jack vp 0.5p
Tcable jack vp front vp Z0=50 TD={cable/299792458/.66}
Rscope front vp 50
'''
        net=net[:net.index('Cpth')]+line+net[net.index('Ediff'):]
    if __name__=='__main__' and ps==2 and battery==3 and L==1 and reg==2.5 and variant in ['RC','RLC']: (here/f'{variant}-{layout}.cir').write_text(net)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for k in ('132','38'):shutil.copy(run.models/('SN74LVC1G'+k+'.cir'),p)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,i,vi,vo=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
        assert t[-1]>57e-9,(layout,L,C,ps,(p/'run.log').read_text()[-500:])
        time=t*1e9
        pulse=1000*(y[0]-y)
        m=run.measure(time,pulse)
        trace=run.f.aligned(time,pulse,m)
        rms=np.sqrt(np.mean((trace-run.goal)**2))
        front=pulse[:np.argmax(pulse)+1]
        tail=pulse[np.argmax(pulse):]
        return np.r_[m[:5],rms,i.max()*1000,max(np.maximum.accumulate(front)-front),max(tail-np.minimum.accumulate(tail))],trace
def execute(file,cases,plot=False):
    profiles={}
    with (here/file).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('variant R5 R6 C9 C10 R9 R8_ohm_or_nH C12 C14 layout step_ps battery reg pkg_nH pin_pF magnitude_mV width_ns fall_ns recovery_ns charge_pC RMSE_mV U3_mA reverse_mV rebound_mV'.split())
        for case,(m,y) in zip(cases,pool.map(simulate,cases)):
            k,v,lay,ps,*args=case
            w.writerow([k,*v[:7],(v[7] if len(v)>7 else 6.8) if k=='RC' else 0,lay,ps,*args,*np.round(m,6)])
            if plot and ps==2 and args==[3,2.5,1,.55]:profiles[lay,k]=y
            f.flush()
    if plot:
        for lay in ('direct','field','shared'):
            np.savetxt(here/(lay+'.csv'),np.c_[run.x,-run.goal,-profiles[lay,'RC'],-profiles[lay,'RLC']],delimiter=',',header='ns,PM4_mV,RC_mV,RLC_mV',comments='',fmt='%.6f')
if __name__=='__main__':
    cases=[]
    for k,v in [('RC',rc),('RLC',rlc)]:
        cases.extend((k,v,lay,2,3,2.5,1,.55) for lay in ('direct','field','shared'))
        cases.extend((k,v,'direct',ps,b,2.5,l,c) for ps,b,l,c in [(1,3,1,.55),(5,3,1,.55),(5,2.5,1,.55),(5,3,.25,.8),(5,3,.5,.55),(5,3,2,.55)])
    execute('results.csv',cases,True)
