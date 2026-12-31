import os,csv,sys,bisect,math,concurrent.futures,re
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def case(name,ms=3,dt=80,**params):
    from engine import run,vector
    deck=Path('bridge.cir').read_text()
    params.setdefault('gain',8.25)
    for k,x in params.items():
        deck,count=re.subn(r'(?<!\w)'+k+r'=\S+',k+'='+str(x),deck,count=1)
        assert count
    deck=deck.replace('.tran 80n 3m 0 80n',f'.tran {dt}n {ms}m 0 {dt}n')
    if params.get('init')==0: deck=re.sub(r'(?m)^\.ic .*$', '',deck)
    run(deck)
    t,h,r,m,ov,kill,cmd,drv,ac,mon,integ,ip,isec=map(vector,'time hv raw mid ov kill cmd drv acin mon integ i(lp) i(ls)'.split())
    assert t[-1]>=ms*.001-1e-10
    k=bisect.bisect_left(t,t[-1]-0.0001)
    j=bisect.bisect_left(t,t[-1]-0.002)
    def avg(fn):
        return sum((t[q]-t[q-1])*(fn(q)+fn(q-1))/2 for q in range(k+1,len(t)))/(t[-1]-t[k])
    def mean(z):return avg(lambda q:z[q])
    def pp(v,start=k):return (max(v[start:])-min(v[start:]))*1000
    def peak(v):return max(abs(min(v)),abs(max(v)))
    arm=next((t[q]*1e3 for q in range(len(t)) if kill[q]>.5),-1)
    ps=avg(lambda q:ip[q]*drv[q])
    ib=avg(lambda q:abs(ip[q]))
    if ms>=60:
        with open(name+'-trace.csv','w',newline='') as stream:
            tab=csv.writer(stream,lineterminator='\n');tab.writerow(['ms','V','int'])
            for ix in range(ms*2+1):
                b=min(len(t)-1,bisect.bisect_left(t,ix/2000))
                tab.writerow([round(t[b]*1000,5),round(h[b],6),round(integ[b],6)])
    row=dict(case=name,ms=ms,hv=mean(h),maxhv=max(h),minhv=min(h),raw=mean(r),mon=mean(mon),pp100us_mV=pp(h),pp2ms_mV=pp(h,j),trip_ms=arm,pkA=peak(ip),endpkA=peak(ip[k:]),rmsA=math.sqrt(avg(lambda q:ip[q]**2)),sec_Vpk=peak(ac[k:]),BTL_out_W=ps,abs_Iavg=ib,cmdpk=peak(cmd[k:]),int_end=integ[-1],points=len(t))
    row={k:round(v,8) if isinstance(v,float) else v for k,v in row.items()}
    print(name,row['hv'],row['maxhv'],row['pkA'],row['endpkA'],row['cmdpk'],row['trip_ms'],flush=True)
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=row.keys(),lineterminator='\n');w.writeheader();w.writerow(row)
    return row
def batch(tests):
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        jobs=[pool.submit(case,n,**kw) for n,kw in tests.items()]
        return [j.result() for j in jobs]
