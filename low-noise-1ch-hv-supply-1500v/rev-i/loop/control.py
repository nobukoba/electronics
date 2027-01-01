"""Rev I.2 closed-loop switch-level study. All startup energies zero."""
import re,sys,os,csv,concurrent.futures as cf
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[1]/'rev-e'))
def net(name,ms=95,dt=40,ramp=60,kp=270,ki=135000,limit=1.65,extra=0,vin=5,rel=10,stuck=10,fbfail=10,km=.998,trip=2.3):
    s=(p.parent/'steady.cir').read_text()
    s=s[s.index('Rpath '):s.index('.ic v(a)')]
    s=s.replace('100u ic=5','100u ic=0').replace('Ilogic bus 0 50m','Blogic bus 0 I=0.05*min(1,max(0,v(bus)/3))')
    s=s.replace('Vaon aon_3v3 0 3.3','Vaon aon_3v3 0 pwl(0 0 1m 3.3)').replace('Vref ref_set 0 1.5','Vref ref_set 0 pwl(0 0 1m 1.5)').replace('Vset set 0 1.5','')
    s=re.sub('(?m)^Vy[hl] .*\n','',s)
    s=s.replace('*(v(kill)<0.5)','*v(permit)')
    s=re.sub('(?m)^Vx[hl] .*\n','',s)
    head=f"""HV01 Rev I.2 {name} / phase PI, nested current limiting and hard latch
.param ratio=60 lp=72.03u km={km} rs=70 cpar=20p load=1.5meg
.param release={rel} fault={fbfail} protect=1 dump=1t vtrip=1.50
.param kp={kp} ki={ki} ss={ramp}m lim={limit} itrip={trip}
.options reltol={'1e-5' if dt<=20 else '4e-5'} abstol=1e-10 vntol=1e-7 method=gear maxord=2
Vin usb 0 PWL(0 0 1m {vin})
Venable ena 0 pwl(0 0 1.4971m 0 1.4972m 1)
Vbad bad 0 pwl(0 0 {stuck} 0 {stuck+20e-9} 1)
* 0 to 1.5 V smooth reference after power-good
Bramp u 0 V=min(1,max(0,(time-1.5m)/ss))
Bset set 0 V=v(ref_set)*v(u)*v(u)*(3-2*v(u))
Berr err 0 V=v(set)-v(fb)
* phase represented as degrees. bounded integrator and tracking antiwindup
Bpi target 0 V=83*v(set)+kp*v(err)+v(trim)
Binteg 0 trim I=1u*(ki*v(err)+3500*(v(ph)-v(target))+50000*(min(35,max(-35,v(trim)))-v(trim)))
Ctrim trim 0 1u ic=0
* Full-wave current sensing, 40 ns single pole
Babs rect 0 V=sqrt(v(lrout,crin)*v(lrout,crin)/0.0049+4e-4)
Rsns rect isns 100
Csns isns 0 400p
* reduce phase at high peaks. command RC time constant 30 us
Bloop 0 ph I=1u*((max(0,min(158,v(target)))-v(ph))/30u-3e6*max(0,v(isns)-lim))
Cphase ph 0 1u ic=0
* independent overcurrent latch. finite charging delay
Boc 0 oc I=0.02*min(1,max(0,(v(isns)-itrip)*100))*(1-v(oc))+0.02*(v(oc)>0.5)*(1-v(oc))-0.01*(v(oc)<0.5)*v(oc)
Coc oc 0 1n ic=0
Bpermit permit 0 V=v(ena)*min(1,max(0,(.55-v(oc))*10))*min(1,max(0,(.55-v(kill))*10))*(v(bus)>4.3)
* normalized carrier, 100 ns midpoint gap, about 10 ns 10-90 percent
Bxref xtau 0 V=sin(628318.5307179586*(time+40n))
Bxgate gxh 0 V=0.5+0.5*tanh((v(xtau)-0.03141076)*350)
Bxlow gxl 0 V=0.5+0.5*tanh((-v(xtau)-0.03141076)*350)
Btime tau 0 V=sin(628318.5307179586*(time+40n)-0.0174532925199433*max(1,min(158,v(ph)*(1-v(bad))+125*v(bad))))
Bygate gyh 0 V=0.5+0.5*tanh((v(tau)-0.03141076)*350)
Blgate gyl 0 V=0.5+0.5*tanh((-v(tau)-0.03141076)*350)
"""
    if extra:head+=f'Cextra acin hv {extra}f\n'
    return head+s+f""".save v(hv) v(fb) v(ph) v(kill) v(oc) v(isns) i(Lr) i(Vin) v(permit) v(set) v(mon) v(ov) v(bus)
.tran {dt}n {ms}m 0 {dt}n uic
.end
"""
def runone(job):
    from engine import run,vector
    import numpy as np
    name,kw=job
    d=net(name,**kw); (p/(name+'.cir')).write_text(d,encoding='ascii')
    assert '.ic ' not in d and 'Vhold' not in d and d.count('Cem')==90
    import engine
    @engine.c.CFUNCTYPE(engine.c.c_int,engine.c.c_char_p,engine.c.c_int,engine.c.c_void_p)
    def progress(line,*args):
        if b'Reference value' in line:
            (p/(name+'.log')).write_bytes(line)
        return engine.output(line,*args)
    engine.ng.ngSpice_Init(progress,None,None,None,None,None,None)
    engine.progress=progress
    run(d)
    def v(n):return np.ctypeslib.as_array(vector(n))
    t=v('time');hv=v('hv');ph=v('ph');ip=v('i(lr)');usb=v('i(vin)')
    assert t[-1]>=kw.get('ms',95)*1e-3-1e-10
    def first(x):
        if not x.any():return -1
        return t[x.argmax()]*1e3
    def peak(x):return max(x.max(),-x.min())
    end=min(t[-1],kw.get('rel',10),kw.get('fbfail',10))
    a,b=t.searchsorted([max(0,end-.002),end])
    q=slice(a,b+1)
    def avg(x):return np.trapezoid(x[q],t[q])/(t[b]-t[a])
    sm=t.searchsorted(np.arange(0,t[-1],20e-6))
    def write(s,header,arr,fmt='%.10g'):
        np.savetxt(p/(name+s+'.csv'),np.array(arr).T,fmt=fmt,delimiter=',',header=header,comments='')
    write('-start','ms,set_V,hv_V,phase_deg,primary_A,usb_A,oc,ov_latch,permit,bus_V', [t[sm]*1000,*[x[sm] for x in [v('set'),hv,ph,ip,-usb,v('oc'),v('kill'),v('permit'),v('bus')]]])
    if (v('oc')>.5).any():
        at=t[(v('oc')>.5).argmax()]
        z=slice(*t.searchsorted([at-5e-6,at+5e-6]))
        write('-trip','relative_us,primary_A,rectified_A,latch,permit',[(t[z]-at)*1e6,ip[z],v('isns')[z],v('oc')[z],v('permit')[z]])
    # 200 cycles, 500 samples per cycle. Also report raw adaptive data pp.
    step=20e-9
    ts=end-2e-3+step*np.arange(100000)
    h=np.interp(ts,t,hv);wave=h.reshape(200,500).mean(0)
    write('-cycle','ns,mean_removed_mV',[np.arange(500)*20,(wave-wave.mean())*1000])
    write('-end','us,hv_V,primary_A,phase_deg',[(ts[-2000:]-end)*1e6,h[-2000:],np.interp(ts[-2000:],t,ip),np.interp(ts[-2000:],t,ph)],'%.12g')
    rows=[name,t[-1]*1e3,len(t),hv[0],avg(hv),hv.max(),np.ptp(hv[q])*1e3,np.ptp(wave)*1e3,2*abs(np.fft.rfft(wave-wave.mean())[1])/500*1000,avg(v('mon')),avg(ph),peak(ip),peak(ip[q]),np.sqrt(avg(ip**2)),-usb.min(),-avg(usb),first(v('isns')>kw.get('limit',1.65)),first(v('oc')>.5),first(v('kill')>.5),first(hv>1499),v('permit')[-1],hv[-1],v('ov').max()]
    with (p/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case ms points initial_V HV_V peak_V raw_mVpp sync_mVpp fundamental_mVpk MON_V phase_deg Ip_max_A Ip_end_pk_A Ip_end_rms_A USB_peak_A USB_A limit_ms oc_ms ov_ms reach1499_ms enable_end final_V OV_max_V'.split())
        w.writerow(rows)
    print(name,*[round(z,6) for z in rows[4:]],flush=True)
if __name__=='__main__':
    import json
    cases=json.loads((p/'jobs.json').read_text(encoding='utf-8-sig'))
    with cf.ProcessPoolExecutor(int(os.getenv('JOBS','5'))) as pool:list(pool.map(runone,[(n,cases[n]) for n in sys.argv[1:] or cases]))






