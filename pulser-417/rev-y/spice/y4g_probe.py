# Compare Y4 and Y4G with identical 7-port model. vp is board GND, SPICE node 0 is VEE.
import y4_local as loc
from y4_local import *
from itertools import product
target=dst.parent/'gnd'
def pad(job):
    version,l,t,cap=job
    loc.dst=target if version=='Y4G' else dst
    src=with_local(l,-1,'nom',0,(dst/'0.2.inc').read_text())
    if cap:
        src=src.replace('R12 base vp',f'Ctip base vp {cap}p\nRtip base vp 10Meg\nR12 base vp')
        assert 'Ctip base vp' in src
    tm,y,g,r=probe((t,'nom',50,'trap'),10,src,False,'wave')
    return [*job,*metrics(tm,y),sum(np.diff((g>r/2).astype(int))==1)]
if __name__=='__main__':
    jobs=list(product(['Y4'],[1,3],[0,25,70],[0]))+list(product(['Y4G'],[1,3],[0,25,70],[0,1,10]))
    batch('../Y4/gnd/probe-load.csv',pad,jobs,'version length temp probe_pF '+fields+' v25 v100 tail absolute late drives')
