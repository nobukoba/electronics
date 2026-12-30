from field import here,np,csv
import sys,os,tempfile,shutil,subprocess
sys.path.insert(0,str(here.parents[1]/'rev-k/spice'))
from run import deck,models,measure
field=np.loadtxt(here/'field.csv',delimiter=',',skiprows=1)
def sim(length,load,er=4.3,L=1.5,C=.5,step=5):
    z,delay=field[(field[:,0]==.005)&(field[:,3]==er)][0,-2:]
    s=deck((180,120,10,3.9,22,330,1),3,step=step)
    nt=f"""Ct6 clk vp .15p
Ct7 delay vp .15p
Ct8 inv vp .15p
Ct9 drv vp .15p
Cvia out vp {C}p
Lvia out bstart {L}n
Tpad bstart vp bend vp Z0={z} TD={delay*4.8}p
Lcontact bend jack 0.5n
Ccontact jack vp 0.5p
Tcable jack vp front vp Z0=50 TD={length/299792458/.66}
Rscope front vp {load}
Ebuf buf 0 front vp 1
Rbw buf bw 1k
Cbw bw 0 0.31831p
"""
    s=s[:s.index('Cpth')]+nt+s[s.index('Ediff'):]
    s=s.replace('v(diff) v(clk) v(inv) v(drv)','v(diff) v(bw) v(clk) v(jack,vp)').replace('p 58n','p 68n')
    if (length,load,er,L,C,step)==(1,50,4.3,1.5,.5,5):(here/'sma.cir').write_text(s)
    with tempfile.TemporaryDirectory() as td:
        p=type(here)(td)
        for k in ('132','38'):shutil.copy(models/('SN74LVC1G'+k+'.cir'),p)
        (p/'run.cir').write_text(s)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        t,y,b,clk,jack=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
        assert t[-1]>67e-9,(p/'run.log').read_text()[-450:]
    t*=1e9
    t-=t[np.where(clk>1.5)[0][0]]
    v,b,j=[1000*(a[0]-a) for a in (y,b,jack)]
    stats=measure(t,v);scope=measure(t,b)
    return [length,load,er,L,C,step,*stats[:3],stats[-1]-measure(t,j)[-1],*scope[:2]],(t,v,b,j)
if __name__=='__main__':
    cases=[(l,r) for l in (.2,1,2) for r in (45,50,55)]+[(1,50,4),(1,50,4.6),(1,50,4.3,.8,.25),(1,50,4.3,2.5,1),(1,50,4.3,1.5,.5,2.5)]
    traces=[np.arange(0,38,.01)]
    with (here/'cable.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('m ohm er Lvia_nH Cvia_pF ps peak_mV FWHM_ns edge_ns flight50_ns peakBW_mV FWHM_BW_ns'.split())
        for case in cases:
            row,(t,v,b,j)=sim(*case)
            w.writerow(np.round(row,5));f.flush()
            if len(case)==2 and case[0]==1:
                traces.append(np.interp(traces[0],t,-v))
                if case[1]==50:traces.extend([np.interp(traces[0],t,-a) for a in (j,b)])
    np.savetxt(here/'traces.csv',np.array(traces).T,delimiter=',',header='ns,45R,50R,jack50,scope500MHz,55R',comments='',fmt='%.5f')

