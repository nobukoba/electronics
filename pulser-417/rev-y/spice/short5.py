from multi_run import *
from functools import lru_cache
dest=folder.parent/'short5'
dest.mkdir(exist_ok=True)
@lru_cache(None)
def component(nh):return model(nh)
def trial(job, *, deck=None, line_z=50, steps=None, capture=False):
    p,label,tag,cap,r,d,quick=job
    nh,a,b,c,e,f,g=p
    winding,lh=component(nh)
    net=(folder/(label+'.cir')).read_text() if deck is None else deck
    net=net.split('L1 ac coil')[0]+winding+'Lpad5'+net.split('Lpad5')[1]
    pars=dict(R9=a,R_L2=b,R6=c,C9=f'{e}p',C10=f'{f}p',C12=f'{g}p',Rscope=r)
    if d:
        d=d.copy()
        if 'shunt' in d:net=net.replace('R7 pin',f"C14 post vp {d.pop('shunt')}p\nR7 pin")
    if d and 'L1' in d:
        d['L1']=str(float(d['L1'][:-1])*lh/82)+'n'
        for k in ['Cpar','Rloss']:del d[k]
        d['C12']=str(float(d['C12'][:-1])-1+g)+'p'
        net=re.sub(r'(?m)^(CM[0-9]+ .*? )([0-9.]+)p',lambda m:m[1]+str(float(m[2])*d['board'])+'p',net)
    if d:pars.update(d)
    if tag=='long':net=net.replace('10p 160n','10p 1500n')
    for step in steps or ([2,1] if tag.startswith('fine') else [10,5,2]):
        res=run(('short',dict(pars,step=step)),line=(1,line_z,cap),netlist=net,preview=quick)
        if res is not None and (tag!='long' or res[1][-1]>=1499.99):break
        res=None
    if res is None:raise RuntimeError(job)
    if capture:return step,res
    m,t,v=res;t-=t[v.argmin()]
    assert np.isfinite(m).all()
    ev=events(t,v,10)
    if not quick and tag=='nom' and r==50 and cap==5:
        grid=np.arange(-5,32,.02)
        np.savetxt(dest/f'{label}-{nh}.csv',np.c_[grid,np.interp(grid,t,v)],delimiter=',',header='ns,mV',comments='',fmt='%.6g')
    if tag=='long':
        np.savetxt(dest/'late.csv',[[x,min(v[t>x]),max(v[t>x]),t[-1],len(ev)-1] for x in (15,50,100,500,1000)],delimiter=',',header='start_ns,min_mV,max_mV,end_ns,extra',comments='')
    return [*p,label,tag,cap,r,step,*np.round([-m[0],m[1],m[2],m[3],m[4],m[5],m[6],min(v[(t>9)&(t<25)]),min(v[(t>7.6)&(t<25)])],5),len(ev)-1]
def test(name,tasks):
    for h in set(j[0][0] for j in tasks):component(h)
    with ThreadPoolExecutor(9) as pool,(dest/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('nH R9 L2 R6 C9 C10 C12 model tag pF ohms step peak width fall recovery pre positive current tail after7p6 extra'.split())
        for row in pool.map(trial,tasks):w.writerow(row);fp.flush()
def sweep(name,params):test(name,[(p,'seven','nom',5,50,{},True) for p in params])
if __name__=='__main__':
    sweep('first',[(n,18,10,91,e,f,1) for n in (47,56,68) for f in (22,27,30,33,36) for e in (4.7,10)])
    sweep('second',[(68,a,b,c,e,f,g) for a,b,c,f in [(15,10,75,39),(16,10,82,39),(18,10,91,36),(15,10,82,36),(10,15,82,36),(22,3.3,82,36)] for e in (3.9,6.8,10,15) for g in (1,3.3,6.8)])
    sweep('split',[(68,a,b,c,e,f,g) for a,b in [(3.3,22),(10,15),(15,10),(20,5.1),(24,1)] for c,f in [(75,39),(82,36),(82,39)] for e,g in [(3.9,4.7),(4.7,4.7),(4.7,3.3),(3.3,6.8),(6.8,2.2)]])
    test('tune',[(p,'seven',k+str(x),5,50,{k:x},True) for p in [(68,15,10,75,3.9,39,4.7),(68,18,10,91,6.8,36,1),(68,10,15,75,4.7,39,3.3),(68,3.3,22,75,4.7,39,3.3)] for k,xx in [('R2',[390,470,620,680,750,820]),('R7',[330,1000,3300,47000]),('shunt',[2.2,4.7,10,15]),('R11',[390,680,820])] for x in xx])
    test('bias',[(p,'seven',str(k)+'_'+str(x),5,50,dict(R2=k,R7=x),True) for p in [(68,18,10,91,6.8,36,1),(68,18,10,91,3.9,36,3.3),(68,3.3,22,75,4.7,39,3.3),(68,5.1,22,75,3.9,39,4.7),(68,10,15,75,4.7,39,3.3),(72,18,10,91,6.8,39,1),(72,18,10,91,10,39,1)] for k in [470,510,560,820] for x in [4700,6800,10000,22000]])
