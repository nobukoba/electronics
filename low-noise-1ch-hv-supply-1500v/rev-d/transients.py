"""Long settling and removal of a resistive load. Run after sweep.py."""
from pathlib import Path
import os,csv,bisect,concurrent.futures
os.chdir(Path(__file__).resolve().parent)
def test(name):
    from engine import run,vector
    net=Path('hv.cir').read_text()
    if name=='settle':
        net=net.replace('load=1.5meg','load=1t').replace('80m 0','200m 0')
        end=0.2
    else:
        net=net.replace('Rload hv 0 {load}','Bload hv 0 I=v(hv)/1.5meg*min(1,max(0,(0.05001-time)/10u))')
        end=0.08
    run(net)
    t,h,m=map(vector,['time','hv','mon'])
    assert t[-1]>end-1e-10
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['end_ms','window_ms','min_V','max_V','pp_mV','end_MON_V'])
        for b,win in [(0.05,0.002),(0.08,0.03),(0.08,0.002),(end,0.01),(end,0.002),(end,0.0001)]:
            i=bisect.bisect_left(t,b-win)
            j=bisect.bisect_right(t,b+1e-12)
            a,z=min(h[i:j]),max(h[i:j])
            w.writerow([round(x,8) for x in [b*1000,win*1000,a,z,(z-a)*1000,m[j-1]]])
    print(name,Path(name+'.csv').read_text(),flush=True)
if __name__=='__main__':
    with concurrent.futures.ProcessPoolExecutor(2) as p:
        list(p.map(test,['settle','release']))
