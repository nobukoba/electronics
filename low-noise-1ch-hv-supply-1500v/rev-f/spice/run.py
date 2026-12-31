from pathlib import Path
import sys,os,csv,bisect,concurrent.futures,re
here=Path(__file__).resolve().parent
prev=here.parents[1]/'rev-e'
sys.path.insert(0,str(prev))
nodes='bus set drv acin raw mid hv fb ov mon kill'
def deck(kind,field,duration,probe=False,dt=80):
    s=(prev/'bridge.cir').read_text()
    s=s.replace('HV01 Rev E2','HV01 Rev F '+kind)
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
        assert len(caps)==60
        s=s.replace('Cx acin hv {cx}','\n'.join(caps))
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
    if name in ['screen','bare','release','start','release_F2','coarse_F2','dense_F2','free_F2','pads_F2']: (here/(name+'.cir')).write_text(s,encoding='ascii')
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
tests=[('bare','c2-0-24',105,False,80),('screen','c2-1-24',105,False,80),
       ('fine','c2-1-24',105,False,40),('meter','c2-1-24',105,True,80),
       ('start','c2-1-24',230,False,80),('coarse','c4-1-24',105,False,80),
       ('release','c2-1-24',7,False,80),('fault','c2-1-24',7,False,80)]
retests=[(n+'_F2',f,7,False,80) for n,f in [('coarse','c4-1-24'),('coarse47p','c4-1-24'),('release','c2-1-24'),('fault','c2-1-24'),('release47p','c2-1-24'),('fault47p','c2-1-24')]]
if __name__=='__main__':
    if 'retest' in sys.argv:tests=retests
    if 'pads' in sys.argv:tests=[('pads_F2','c1-1-24-tp',105,False,40),('loaded_F2','c1-1-24-tp',105,True,40)]
    if 'mesh' in sys.argv:tests=[('dense_F2','c1-1-24',105,False,40),('free_F2','c1-0-24',105,False,40),('releaseDense_F2','c1-1-24',7,False,40),('faultDense_F2','c1-1-24',7,False,40)]
    if 'audit' in sys.argv:tests=[('strict_F2','c2-1-24',105,False,20),('barefine_F2','c2-0-24',105,False,40),('cap47p_F2','c2-1-24',105,False,40)]
    with concurrent.futures.ProcessPoolExecutor(int(os.getenv('SPICE_JOBS','8'))) as pool:
        futures=[pool.submit(test,t) for t in tests]
        for ft in concurrent.futures.as_completed(futures):
            rows=ft.result()
            with (here/(rows[0][0]+'.csv')).open('w',newline='') as f:
                w=csv.writer(f,lineterminator='\n')
                w.writerow('case node duration_ms maxstep_ns points min max mean100us pp100us pp2ms trip_ms'.split())
                w.writerows(rows)
