from pathlib import Path
import sys,os,csv,bisect,concurrent.futures,re
here=Path(__file__).resolve().parent
prev=here.parents[1]/'rev-e'
sys.path.insert(0,str(prev))
nodes='bus set drv acin raw mid hv fb ov mon kill aon_3v3 ref_set vm'
def deck(kind,field,duration,probe=False,dt=80):
    s=(prev/'bridge.cir').read_text()
    s=s.replace('HV01 Rev E2','HV01 Rev G '+kind)
    if field:
        table=csv.DictReader((here.parent/'em'/(field+'.csv')).open())
        seen=set();caps=[]
        for row in table:
            a,b=row['target'],row['other']
            key=tuple(sorted([a,b]))
            if key in seen:continue
            seen.add(key)
            v=float(row['mutual_fF'])
            assert v>=0
            if b=='return':b='0'
            caps.append(f'Cem{len(caps)+1} {a} {b} {v}f')
        assert len(caps)==90
        s=s.replace('Cx acin hv {cx}','\n'.join(caps))
    s=s.replace('Bset set 0 V=1.5*dial','''* Low impedance proxies, no regulator dynamics
Vaon va 0 3.3
Raon va aon_3v3 1
Vref vr 0 1.5
Rref vr ref_set 1
Rpot ref_set 0 10k
Evm vx 0 bus 0 0.5
Rvm vx vm 1
Bset set 0 V=v(ref_set)*dial''')
    if kind.startswith('aux'):
        s=s.replace('.options',''.join(f'Rtest{i} {n} 0 1meg\nCtest{i} {n} 0 100p\n' for i,n in enumerate(['aon_3v3','ref_set','vm']))+'.options')
    if probe:
        s=s.replace('Rmeter mon 0 10meg','Rmeter mon 0 1meg\nCmeter mon 0 100p')
    if kind.endswith('_F2'):
        # Once the detector crosses 0.5, finish the transition even if OV falls.
        s=s.replace('Ckill kill 0 1n','Bhold 0 kill I=(v(kill)>0.5)*max(0,1-v(kill))*5m'+'\n'+'Ckill kill 0 1n')
        if '47p' in kind:s=s.replace('Cov ov 0 22p','Cov ov 0 47p')
    if kind.startswith('start'):
        s=re.sub(r'(?m)^\.ic .*$', '',s).replace('gain=9.827','gain=8.25').replace('ramp=0','ramp=45m')
    if kind.startswith('release'):s=s.replace('release=10','release=3m')
    if kind.startswith('fault'):s=s.replace('fault=10','fault=3m')
    if dt==20:s=s.replace('tr=1e-4','tr=1e-5')
    if dt==40:s=s.replace('tr=1e-4','tr=3e-5')
    s=re.sub(r'(?m)^\.save .*$', '.save '+' '.join('v('+x+')' for x in nodes.split())+' i(Lp)',s)
    return s.replace('80n 3m 0 80n',f'{dt}n {duration}m 0 {dt}n')
def test(args):
    from engine import run,vector
    name,field,duration,probe,dt=args
    s=deck(*args)
    (here/(name+'.cir')).write_text(s,encoding='ascii')
    run(s)
    t=vector('time')
    assert t[-1]>=duration/1000-1e-10
    m=bisect.bisect_left(t,t[-1]-0.002);k=bisect.bisect_left(t,t[-1]-1e-4)
    rows=[]
    for n in nodes.split()+['i(lp)']:
        x=vector(n)
        avg=sum((t[i]-t[i-1])*(x[i]+x[i-1])/2 for i in range(k+1,len(t)))/(t[-1]-t[k])
        rows.append([name,n,duration,dt,len(t),min(x),max(x),avg,max(x[k:])-min(x[k:]),max(x[m:])-min(x[m:])])
    if name.endswith('_F2') and duration>=100:
        with (here/(name+'-trace.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['t_us','hv_V','fb_V','ov_V','mon_V','acin_V'])
            vals=[vector(n) for n in ('hv','fb','ov','mon','acin')]
            for q in range(1001):
                a=bisect.bisect_left(t,t[-1]-40e-6+q*40e-9)
                a=min(a,len(t)-1)
                w.writerow([round((t[a]-t[-1])*1e6,6),*[round(x[a],8) for x in vals]])
    kill=vector('kill')
    trip=next((t[i]*1e3 for i in range(len(t)) if kill[i]>.5),-1)
    for r in rows:r.append(trip)
    print(name,rows[6],flush=True)
    return rows
tests=[(n+'_F2',f'c{h}-{g}-24',t,n=='meter',dt) for n,h,g,t,dt in [
('fault',1,1,7,40),('release',1,1,7,40),('start',1,1,230,80),
('free',1,0,105,40),('dense',1,1,105,40),('aux',1,1,105,40),
('meter',1,1,105,40),('mesh',2,1,105,40),('strict',1,1,105,20),('freeStrict',1,0,105,20),('startFine',1,1,230,40)]]
if __name__=='__main__':
    if len(sys.argv)>1:tests=[t for t in tests if t[0] in sys.argv[1:]]
    with concurrent.futures.ProcessPoolExecutor(int(os.getenv('SPICE_JOBS','8'))) as pool:
        futures=[pool.submit(test,t) for t in tests]
        for ft in concurrent.futures.as_completed(futures):
            rows=ft.result()
            with (here/(rows[0][0]+'.csv')).open('w',newline='') as f:
                w=csv.writer(f,lineterminator='\n')
                w.writerow('case node duration_ms maxstep_ns points min max mean100us pp100us pp2ms trip_ms'.split())
                w.writerows(rows)
