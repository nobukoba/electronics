"""Sensitivity to impulse window, fit order, cable delay and retrigger threshold."""
from linked import *
sys.path.insert(0,str(here.parent/'em'))
from touchstone import extract
def alternative(h):
    f,s=read(h)
    raw=np.loadtxt(here.parent/'em'/f'ports{h}.csv',delimiter=',',skiprows=1)
    early=extract(raw,f,760)
    base=circuit('old')
    for label,ff,ss,n in [('early',f,early,5),('order3',f,s,3),('order7',f,s,7),('band1',f[:101],s[:101],5)]:
        ps=fit(ff,ss,n)
        yield label,base[:base.index('Cvia out')]+net(ps)+base[base.index('Tcable jack'):],abs(response(f[:101],ps)-s[:101]).max()
def simulate_one(item):
    name,model,fiterr,changes,length=item
    m,t,y=simulate.run(('sensitivity',changes),line=(length,50,0),netlist=model)
    t-=t[y.argmin()]
    q=np.where((t>=19)&(t<38))[0]
    j=q[y[q].argmin()]
    # Falling crossings after the main pulse has recovered. No hysteresis.
    crossings=[np.count_nonzero((y[:-1]>-thr)&(y[1:]<=-thr)&(t[1:]>18)) for thr in (5,10,15,20)]
    return [name,fiterr,-m[0],m[1],m[4],m[5],y[j],t[j],*crossings]
def test(h):
    jobs=[(k,v,e,{},1) for k,v,e in alternative(h)]
    model=circuit(h)
    for length in (.5,1,2,3):jobs.append((f'{length}m',model,'',{},length))
    for r in (820,1200):jobs.append((f'R2_{r}',model,'',{'R2':r},1))
    jobs.append(('R12_open',model,'',{'R12':'1G'},1))
    with ThreadPoolExecutor(3) as pool,(here/f'robust{h}.csv').open('w',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('case maxErrTo1GHz peak_mV width_ns reversal_mV positive_mV secondary19_38_mV secondary_ns crossings5 crossings10 crossings15 crossings20'.split())
        for r in pool.map(simulate_one,jobs):
            w.writerow([round(float(v),7) if isinstance(v,(float,np.floating)) else v for v in r]);file.flush()
if __name__=='__main__':test(sys.argv[1])
