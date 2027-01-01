"""ngspice comparative study, not production schematics."""
import sys,re,math,csv,concurrent.futures as cf,os,bisect
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'rev-e'))
def deck(n,mode,dt,ms,kind='rated',extra=0):
    src={'rated':'dense','open':'release','broken':'fault','start':'start'}.get(kind,'dense')
    s=(p.parent/'rev-g'/'spice'/(src+'_F2.cir')).read_text()
    s='HV01 Rev H '+n+'\n'+s.split('\n',1)[1]
    s=re.sub(r' tr=[^ ]+', ' tr='+{80:'1e-4',40:'3e-5',20:'1e-5'}[dt],s)
    if extra:s=s.replace('Ccable hv',f'Cextra acin hv {extra}f\nCcable hv')
    if mode:
        cmd=next(x for x in s.splitlines() if x.startswith('Bcmd'))
        env=cmd.split('V=')[1].split('*sin')[0]
        # RF switch Thevenin equiv., amplitude symmetric around 1.65 V.
        k=4/math.pi*12.5/(1+(2*math.pi*1e5*1e-6)**2)**(mode/2)
        lines=['Benv env 0 V='+env, 'Vclk clk 0 PULSE(-1 1 0 20n 20n 4.98u 10u)',
               f'Bsw sw 0 V=1.65+v(clk)*v(env)/{k:.9f}', 'Rsw sw src 5']
        last='src'
        for j in range(mode):
            lines.extend([f'Rf{j} {last} f{j} 1k',f'Cf{j} f{j} 0 1n ic=1.65',f'Ebuf{j} z{j} 0 f{j} 0 1'])
            last=f'z{j}'
        lines+= [f'Bcmd cmd 0 V=min(11,max(-11,12.5*(v({last})-1.65)))']
        s=s.replace(cmd,'\n'.join(lines))
    s=re.sub(r'(?m)^\.save .*$', '.save v(hv) v(mon) v(kill) v(ov) v(drv) i(Lp) v(acin)',s)
    s=re.sub(r'(?m)^\.tran .*$',f'.tran {dt}n {ms}m 0 {dt}n uic',s)
    return s
def calc(row):
    from engine import run,vector
    name,mode,dt,ms,*rest=row
    v=deck(*row)
    (p/(name+'.cir')).write_text(v,encoding='ascii')
    run(v)
    t=vector('time')
    assert t[-1]>=ms/1000-1e-10
    m=bisect.bisect_left(t,t[-1]-.002)
    k=bisect.bisect_left(t,t[-1]-1e-4)
    def avg(x):return sum((x[i]+x[i-1])*(t[i]-t[i-1]) for i in range(k+1,len(t)))/2/(t[-1]-t[k])
    hv=vector('hv');mon=vector('mon');kill=vector('kill');lp=vector('i(lp)');drv=vector('drv')
    trip=next((t[i]*1e3 for i in range(len(t)) if kill[i]>.5),-1)
    rms=math.sqrt(sum(lp[i]**2*(t[i]-t[i-1]) for i in range(k+1,len(t)))/(t[-1]-t[k]))
    out=[name,mode,dt,ms,avg(hv),1000*(max(hv[m:])-min(hv[m:])),max(hv),avg(mon),trip,rms,max(map(abs,lp[k:])),max(map(abs,drv[k:])),max(map(abs,lp))]
    assert all(math.isfinite(x) for x in out[1:])
    print(name,*[round(x,5) for x in out[4:]],flush=True)
    with (p/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n');w.writerow('case poles maxstep_ns duration_ms HV_V HV_mVpp peak_V MON_V trip_ms Ip_rms_A Ip_pk_A drv_pk_V Ip_pk_all_A'.split());w.writerow(out)
if __name__=='__main__':
    cases=[('pilot'+str(j),j,40,7) for j in [0,2,4]]
    if len(sys.argv)>1:
        cases=[(n,int(j),int(dt),int(ms),kind,float(extra)) for n,j,dt,ms,kind,extra in csv.reader((p/'cases.csv').read_text().splitlines()[1:]) if 'all' in sys.argv or n in sys.argv]
    with cf.ProcessPoolExecutor(int(os.getenv('JOBS','6'))) as ex:list(ex.map(calc,cases))

