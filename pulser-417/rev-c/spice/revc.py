"""Run Rev C output model with ngspice. No manufacturer macro-models."""
import os, subprocess, tempfile, csv, re
from pathlib import Path
root=Path(__file__).resolve().parent
def run(jack,model,updates,keys):
    net=(root/('revc-'+model+'.cir')).read_text()
    if jack=='J1':
        net=net.replace('Ljack out front','Ljack edge front')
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
rows=[['port','V','L_nH','C_land_pF','trace_ps','Z_ohm','peak_V','FWHM_ns','peak_sink_mA']]
for jack in ('J1','J2'):
    for v in (2.7,3,3.2):
        for l,c,t,z in ((1,.5,25,60),(2,1,35,80),(4,2,50,110)):
            peak,i,duration=run(jack,'edge',dict(BAT=v,Ljack=str(l)+'n',Cpad=str(c)+'p',Tpcb=str(t)+'p',Zpcb=z,STEPPS='5p'),['peak','current'])
            rows.append([jack,v,l,c,t,z,peak,round(duration,4),round(i*1e3,4)])
save('revc-edge.csv',rows)
