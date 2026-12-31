from match_check import jobs,selected
from receiver_test import run,events,ThreadPoolExecutor,csv,np,sys
from multi_fit import folder,source
from coil_fit import model
import re
coil,l=model()
options={'Y1M':selected,'A':(18,10,100,6.8,39),'B':(20,10,110,4.7,39),'C':(18,10,100,10,39),'D':(22,10,120,4.7,39)}
options.update(E=(18,10,100,4.7,39),F=(16,10,91,6.8,39),G=(16,10,91,10,39),H=(18,10,91,10,43),I=(18,10,100,3.9,39))
def task(args):
    label,variant,tag,cap,term,d,quick=args
    net=source if label in ['legacy','coil'] else (folder/(label+'.cir')).read_text()
    if label!='legacy':net=net.split('L1 ac coil')[0]+coil+'Lpad5'+net.split('Lpad5')[1]
    a,b,c,e,f=options[variant]
    pars=dict(R9=a,R_L2=b,R6=c,C9=f'{e}p',C10=f'{f}p',Rscope=term)
    if d:
        d=d.copy()
        if label!='legacy':
            d['L1']=str(float(d['L1'][:-1])*l/82)+'n'
            for k in ['Cpar','Rloss']:del d[k]
        if label in ('seven','wide'):
            net=re.sub(r'(?m)^(CM[0-9]+ .*? )([0-9.]+)p',lambda m:m[1]+str(float(m[2])*d['board'])+'p',net)
        pars.update(d)
    for step in ((2,1) if tag.startswith('fine') else (10,5,2)):
        res=run(('multi',dict(pars,step=step)),line=(1,50,cap),netlist=net,preview=quick)
        if res is not None:break
    if res is None:raise RuntimeError(args)
    m,t,v=res;t-=t[v.argmin()]
    assert np.isfinite(m).all()
    ev=events(t,v,10)
    if not quick and tag=='nom' and term==50 and variant in options and cap==5:
        grid=np.arange(-5,32,.02)
        np.savetxt(folder/f'{label}-{variant}.csv',np.c_[grid,np.interp(grid,t,v)],delimiter=',',header='ns,mV',comments='',fmt='%.6g')
    return [label,variant,tag,cap,term,step,*np.round([-m[0],m[1],m[4],m[5],m[6],min(v[(t>10.5)&(t<25)])],5),len(ev)-1]
def batch(name,tasks):
    with ThreadPoolExecutor(7) as pool,(folder/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('model variant case pF ohms step_ps peak_mV width_ns pre_mV positive_mV Q1_mA min10p5_25_mV extra10'.split())
        for row in pool.map(task,tasks):w.writerow(row);f.flush()
def mc(label,variant,cap=5,quick=True):
    return [(label,variant,tag,cap,r,d,quick) for tag,_,_,r,_,_,d in jobs(*options[variant]) if tag.startswith('mc')]
if __name__=='__main__':
    for label in sys.argv[1:]:
        batch(label+'-nom',[(label,v,'nom',cap,50,{},False) for v in ['Y1M','A','B','C','D'] for cap in (2,5)])
