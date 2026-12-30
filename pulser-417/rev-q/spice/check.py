from optimize import root,run,chosen,deck,np,csv
import os,tempfile,shutil,subprocess
from pathlib import Path
# Rev L SMA pad line approximation, not an EM extraction from Rev Q.
line=(root.parents[1]/'rev-l/em/sma.cir').read_text()
def simulate(battery,cable,rb):
    net=deck(chosen,battery,step=5).replace('Rb cell raw 15',f'Rb cell raw {rb}')
    net=net.replace('XU3 drv','Vs drv sink 0\nXU3 sink').replace('v(diff) v(clk) v(inv) v(drv)','v(diff) i(Vs) v(vin) v(vp)')
    if cable:
        net=net[:net.index('Cpth')]+line[line.index('Cvia'):line.index('Ebuf')]+net[net.index('Ediff'):]
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for k in ('132','38'):shutil.copy(run.models/('SN74LVC1G'+k+'.cir'),p)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,i,vi,vo=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
        assert t[-1]>57e-9
        return [battery,cable,rb,*np.round([vi[0],vo[0],vo.min(),i.max()*1000,np.sum(np.diff(t)*(i[1:]>.05))*1e9,*run.measure(t*1e9,1000*(y[0]-y))[:2]],6)]
with (root/'check.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('cell_V cable_m Rbat VIN_start Vreg_start Vreg_min U3_mA time_over_50mA_ns peak_mV width_ns'.split())
    with run.ThreadPoolExecutor(4) as pool:
        for row in pool.map(lambda v:simulate(*v),[(3,0,15),(2.5,0,100),(2.6,0,100),(3,1,15)]):
            print(row);w.writerow(row)

