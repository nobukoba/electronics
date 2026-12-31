from pathlib import Path
import os,csv,bisect,concurrent.futures
os.chdir(Path(__file__).resolve().parent)
def case(name,dial='1',load='1.5meg',cp='0.001p',cf='6.8n',step='100n',tol='1e-4',meter='10meg'):
    from engine import run,vector
    net=Path('hv.cir').read_text()
    for k,val in [('dial=1',dial),('load=1.5meg',load),('cp=0.001p',cp),('cf=6.8n',cf),('meter=10meg',meter),('reltol=1e-4',tol)]:
        assert k in net
        net=net.replace(k,k.split('=')[0]+'='+val)
    net=net.replace('100n 80m 0 100n',f'{step} 80m 0 {step}')
    run(net)
    t=vector('time')
    assert t[-1]>=.07999999
    h,m,r,a,u,i,mid=[vector(x) for x in ('hv','mon','raw','amp','src','i(llk)','mid')]
    k=bisect.bisect_left(t,.0799)
    j=bisect.bisect_left(t,.078)
    def pp(v,start=k):return (max(v[start:])-min(v[start:]))*1000
    def avg(v):return sum((t[q]-t[q-1])*(v[q]+v[q-1])/2 for q in range(k+1,len(t)))/(t[-1]-t[k])
    power=sum((t[q]-t[q-1])*(u[q]*i[q]+u[q-1]*i[q-1])/2 for q in range(k+1,len(t)))/(t[-1]-t[k])
    row=[name,dial,load,cp,cf,step,tol,meter,len(t),*[round(x,7) for x in (avg(h),max(h),avg(m),avg(a),pp(r),pp(mid),pp(h),pp(h,j),power,max(map(abs,i)))]]
    with open('D2-'+name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case,dial,load_ohm,Cx_F,Cfilter_F,maxstep_s,reltol,meter_ohm,points,hv_V,peak_V,mon_V,drive_Vpk,raw_mVpp,mid_mVpp,hv100us_mVpp,hv2ms_mVpp,source_W,peak_A'.split(','))
        w.writerow(row)
    if name in ('rated','open','fine','coupled'):
        with open('D2-'+name+'-trace.csv','w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['time_ms','hv_V','amp_Vpk'])
            for q in range(801):
                b=bisect.bisect_left(t,q/10000)
                b=min(b,len(t)-1)
                w.writerow([round(t[b]*1000,7),round(h[b],7),round(a[b],6)])
    print(row,flush=True)
if __name__=='__main__':
    tests={'rated':{},'open':dict(load='1t'),'light':dict(load='10meg'),'half':dict(dial='0.5'),'coupled':dict(cp='0.1p'),'fine':dict(step='50n',tol='3e-5'),'smaller':dict(cf='3.3n'),'meter1M':dict(meter='1meg')}
    import sys
    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as pool:
        jobs=[pool.submit(case,n,**tests[n]) for n in (sys.argv[1:] or tests)]
        for job in jobs:job.result()
