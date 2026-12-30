from fit import *
import re
base=(D.parents[1]/'spice/revf-rate.cir').read_text().replace('match 91','match 560').replace('match 0 180','match 0 51').replace('match 0 18p','match 0 82p').replace('50n 3m','20n 1.3m').split('.meas tran idle')[0]
def freq(args):
    mode,v,r,c=args
    f=1 if mode=='fixed_V' else v/3
    s=base.replace('BAT=3 VTH=1.685 VTL=0.990',f'BAT={v} VTH={1.685*f} VTL={.99*f}').replace('timing 105k',f'timing {r}k').replace('timing vee 1n',f'timing vee {c}n')
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'rate.cir').write_text(s+'.end\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-n','-o','log','rate.cir'],cwd=p,check=True,timeout=40,stdout=subprocess.DEVNULL)
        m=re.search(r'(?mi)^f_hz\s*=\s*([\d.e+-]+)',(p/'log').read_text(errors='replace'))
        assert m,args
        return [*args,float(m[1])]
with ThreadPoolExecutor(max_workers=4) as pool:
    a=list(pool.map(freq,itertools.product(['ratio','fixed_V'],[2.7,3,3.2],[103.95,105,106.05],[.95,1,1.05])))
save('frequency.csv','thresholds BAT R1_kohm C1_nF frequency_Hz',a)
for i in (a[:27],a[27:]):print(i[13],min(r[-1] for r in i),max(r[-1] for r in i))
