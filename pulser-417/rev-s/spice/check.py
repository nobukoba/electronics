from optimize import root,run,chosen,deck,np,csv
import os,tempfile,shutil,subprocess
from pathlib import Path
def simulate(battery,cable,rb,layout='direct',L=1,C=.55,ps=5):
    net=deck(chosen,battery,step=ps).replace('Rb cell raw 15',f'Rb cell raw {rb}')
    net=net.replace('Lpkg drv pin 1n',f'Lpkg drv pin {L}n').replace('Cpin pin vp .55p',f'Cpin pin vp {C}p')
    net=net.replace('XU3 drv','Vs drv sink 0\nXU3 sink').replace('v(diff) v(clk) v(inv) v(drv)','v(diff) i(Vs) v(vin) v(vp)')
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
        (root.parent/'em'/(layout+'.cir')).write_text(net)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for k in ('132','38'):shutil.copy(run.models/('SN74LVC1G'+k+'.cir'),p)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,i,vi,vo=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
        assert t[-1]>57e-9,(layout,L,C,ps,(p/'run.log').read_text()[-500:])
        return [battery,cable,rb,layout,L,C,ps,*np.round([vi[0],vo[0],vo.min(),i.max()*1000,np.sum(np.diff(t)*(i[1:]>.05))*1e9,*run.measure(t*1e9,1000*(y[0]-y))[:2]],6)]
with (root/'check.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('cell_V cable_m Rbat layout pkg_nH pin_pF step_ps VIN_start Vreg_start Vreg_min U3_mA time_over_50mA_ns peak_mV width_ns'.split())
    with run.ThreadPoolExecutor(4) as pool:
        for row in pool.map(lambda v:simulate(*v),[(3,0,15),(2.5,0,100),(2.6,0,100),(3,0,15,'direct',1,.55,2),(3,0,15,'direct',1,.55,1)]+[(3,0,15,'direct',l,c,5) for l in (.01,.25,.5,1,2) for c in (.4,.55,.8)]+[(3,1,15,m,1,.55,2) for m in ('field','shared')]):
            print(row);w.writerow(row)

