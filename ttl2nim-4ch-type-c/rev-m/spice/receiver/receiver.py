"""Rev M CH1. Run in the directory containing the local ngspice model inputs."""
import csv,json,itertools
from pathlib import Path
import numpy as np
import analysis as a
import coax
def crossings(t,y,level):
    i=np.flatnonzero(np.diff(y<level))
    return t[i]+(level-y[i])*(t[i+1]-t[i])/(y[i+1]-y[i])
def test(mi,mo,rs,cl,step):
    circuit=a.net(full=True,rs=rs,edge=1.25,cl=cl)
    for old,new in [('Oin a 0 b 0 coax','Xinput a b inlink'),('Oline tx 0 rx 0 coax','Xoutput tx rx outlink'),('.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)','\n'.join(coax.net(model[str(m)]).replace('coax',label) for m,label in [(mi,'inlink'),(mo,'outlink')]))]:
        assert circuit.count(old)==1
        circuit=circuit.replace(old,new)
    t,src,rx=a.run(circuit,f'tran {step}p 80n 0 {step}p','time src rx')
    t=t*1e9
    assert t[-1]>=79.99 and np.isfinite(rx).all()
    ref=crossings(t,src,1.65)
    assert len(ref)==2
    for v in (-.2,-.4,-.6):
        events=crossings(t,rx,v)
        width=round(events[1]-events[0],5) if len(events)==2 else ''
        yield [mi,mo,rs,cl,step,v,len(events),round(rx.min(),6),round(ref[1]-ref[0],5),width,round(width-(ref[1]-ref[0]),5) if width!='' else '', ' '.join(f'{e:.5f}' for e in events)]
if __name__=='__main__':
    model=json.loads(Path('coax.json').read_text())
    with open('receiver.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('input_m output_m source_ohm load_pF max_step_ps threshold_V crossings min_V input_width_ns output_width_ns delta_width_ns times_ns'.split())
        for args in itertools.product((1.,.25,2.),(1.,.25,2.),(50,40,45,55),(2,5),(6,3)):
            print(args,flush=True)
            w.writerows(test(*args));f.flush()
