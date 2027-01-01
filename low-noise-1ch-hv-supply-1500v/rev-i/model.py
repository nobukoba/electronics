"""Rev I fixed phase feasibility, Python 3, ngspice shared library."""
from pathlib import Path
import csv,math,re,sys,bisect,concurrent.futures as cf,os
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'rev-e'))
def build(turns,phase,vin=5,clamp=True,ms=1,dt=40,extra=0,off=10,k=.998,ls=6.8,cs=330,cap=20):
    s=(p.parent/'rev-h/four.cir').read_text()
    s=s[s.index('Rsec '):]
    s=s[:s.index('.save ')]
    head=f"""HV01 Rev I / equivalent phase shift full bridge, open-loop
.param ratio={420/turns} lp={1.47*turns**2}u km={k} rs=70 cpar={cap}p
.param release={off} fault=10 protect=1 dump=1t vtrip=1.50 init=1500 load=1.5meg
.options reltol={'1e-5' if dt<30 else '4e-5'} abstol=1e-10 vntol=1e-7 method=gear maxord=2
Vin usb 0 {vin}
Rpath usb bus 0.12
Cbus bus 0 100u ic={vin}
Ilogic bus 0 50m
Vaon aon_3v3 0 3.3
Vref ref_set 0 1.5
Vset set 0 1.5
Evm vm 0 bus 0 0.5
.model body D(Is=5n N=1.2 Rs=.03 Tt=5n)
"""
    # Complementary 50% legs. 20 ns ramps, 80 ns fully off per commutation.
    for leg,delay in [('x',0),('y',phase/36)]:
        for side,a,b,d in [('h','bus',leg,delay),('l',leg,'0',delay+5)]:
            z=leg+side
            head+=f"""V{z} g{z} 0 pulse(0 1 {d:.10g}u 20n 20n 4.88u 10u)
B{z} {a} {b} I=v({a},{b})*(1e-8+v(g{z})*(v(kill)<0.5)/0.045)
D{z} {b} {a} body
C{z} {a} {b} 250p
"""
    head+=f"""Edrv drv 0 x y 1
Lr x lrout {ls}u
Rr lrout crin 0.07
Cr crin pri {cs}n
Rp pri dot 0.05
Lp dot y {1.47*turns**2}u
Ls sd 0 {{lp*ratio*ratio}}
K1 Lp Ls {{km}}
"""
    if extra:head+=f'Cextra acin hv {extra}f\n'
    if clamp:head+='Vhold hv 0 1500\n'
    return head+s+'.save v(hv) v(acin) v(bus) i(Vin) i(Lr) v(kill) v(ov) v(mon) v(x) v(y)'+(' i(Vhold)' if clamp else '')+f'\n.tran {dt}n {ms}m 0 {dt}n uic\n.end\n'
def sim(row):
    from engine import run,vector
    name,*args=row
    net=build(*args)
    if not name.startswith('_'):(p/(name+'.cir')).write_text(net,encoding='ascii')
    run(net)
    t=vector('time');assert t[-1]>=args[4]*.001-1e-10
    end=min(t[-1],args[7] if len(args)>7 else 10)
    b=bisect.bisect_left(t,end)
    a=bisect.bisect_left(t,end-.0001)
    m=bisect.bisect_left(t,end-.002)
    def avg(x,sq=False):
        return sum((t[j]-t[j-1])*(x[j]**2+x[j-1]**2 if sq else x[j]+x[j-1])*.5 for j in range(a+1,b+1))/(t[b]-t[a])
    hv=vector('hv');ip=vector('i(lr)');kill=vector('kill');ac=vector('acin')
    trip=next((t[j]*1000 for j in range(len(t)) if kill[j]>.5),-1)
    v=[name,*args[:3],avg(vector('i(vhold)'))*1000 if args[3] else '',avg(hv),1000*(max(hv[m:b+1])-min(hv[m:b+1])),max(hv),-avg(vector('i(vin)')),avg(vector('bus')),math.sqrt(avg(ip,True)),max(map(abs,ip[a:b+1])),max(map(abs,ip)),max(ac[a:b+1])-min(ac[a:b+1]),trip,avg(vector('mon')),max(vector('ov')),min(vector('x')),max(vector('x'))]
    assert all(math.isfinite(z) for z in v[1:] if z!='')
    return v
header='case turns phase_deg source_V surplus_mA HV_V ripple_mVpp max_HV_V USB_A bus_V primary_rms_A primary_pk_A primary_pk_all_A secondary_Vpp trip_ms MON_V peak_OV_V min_X_V max_X_V'.split()
def batch(rows,out):
    with cf.ProcessPoolExecutor(int(os.getenv('JOBS','8'))) as pool,(p/out).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header)
        for r in pool.map(sim,rows):
            w.writerow(r);f.flush();print(r[0],*[round(x,5) for x in r[4:15] if x!=''],flush=True)
if __name__=='__main__':
    batch([(f'_t{n}p{phase}',n,phase,5,True,1,40) for n in [7,8,14] for phase in [60,100,140,180]],'sweep.csv')
