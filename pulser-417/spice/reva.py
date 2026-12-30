"""Run both Rev A behavioral models with ngspice. No manufacturer macro-models."""
import os, subprocess, tempfile, csv, re
from pathlib import Path
root=Path(__file__).resolve().parent
def run(model,updates,keys):
    net=(root/('reva-'+model+'.cir')).read_text()
    for name,value in updates.items():
        net,n=re.subn(r'\b'+name+r'=\S+',name+'='+str(value),net)
        assert n==1,name
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        if model=='edge':
            net=net.replace('.end', '''.control
set noaskquit
run
wrdata pulse.tsv v(scope)
quit
.endc
.end''')
        (p/'run.cir').write_text(net)
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-n','-o','run.log','run.cir'],cwd=p,timeout=15,check=True,stdout=subprocess.DEVNULL)
        output=(p/'run.log').read_text(errors='replace')
        if model=='edge':
            rows=[tuple(map(float,line.split())) for line in (p/'pulse.tsv').read_text().splitlines()]
            level=(min(y for t,y in rows)+rows[0][1])/2
            hits=[t+(u-t)*(level-y)/(z-y) for (t,y),(u,z) in zip(rows,rows[1:]) if (y-level)*(z-level)<0]
            assert len(hits)==2
            duration=(hits[1]-hits[0])*1e9
        return [float(re.search(r'(?mi)^'+k+r'\s*=\s*([-+.e0-9]+)',output)[1]) for k in keys]+([duration] if model=="edge" else [])
def save(name,rows):
    with (root/'results'/name).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    for row in rows: print(*row)
rates=[['Vth_high_V','Vth_low_V','rate_Hz','no_load_min_V','unplugged_min_V','DC_V']]
for hi,lo in [(1.685,.99),(1.5,.94),(1.87,1.0)]:
    hz,idle,stop,offset=run('rate',dict(VTH=hi,VTL=lo),['f_hz','idle_before','idle_after','offset'])
    assert abs(idle)<.001 and abs(stop)<.001
    rates.append([hi,lo,hz,idle,stop,offset])
save('reva-rate.csv',rates)
edges=[['supply_V','assumed_Ron_ohm','assumed_tpd_ns','step_ps','peak_V','width_at_minus400mV_ns','peak_sink_mA','fwhm_ns']]
for v,r,t in [(3,15,3.5),(2.7,15,3.5),(3.2,15,3.5),(3,10,2),(3,22,5.3),(3.3,10,3.5)]:
    for step in [10,5]:
        peak,width,i,duration=run('edge',dict(BAT=v,RON=r,TPD=str(t)+'n',STEPPS=str(step)+'p'),['peak','width400','current'])
        edges.append([v,r,t,step,peak,round(width*1e9,4),round(i*1000,4),round(duration,4)])
    assert abs(edges[-1][4]-edges[-2][4])<.002 and abs(edges[-1][5]-edges[-2][5])<.03
save('reva-edge.csv',edges)
