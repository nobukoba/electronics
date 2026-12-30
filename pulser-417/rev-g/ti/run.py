"""Run with the official, unmodified TI .cir files, not redistributed."""
from pathlib import Path
import hashlib,itertools,os,subprocess,tempfile,csv,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parent
models=Path(os.environ.get('TI_MODELS',root/'models'))
source=(root/'ti.cir').read_text()
def sim(params):
    mode,bat,c11,stray,r5,c9=params
    net=source.replace('BAT=3',f'BAT={bat}').replace('vp 8.2p',f'vp {c11}p').replace('vp 0.001p',f'vp {stray}p').replace('ac match 470',f'ac match {r5}').replace('match vp 10p',f'match vp {c9}p')
    if mode=='feedback':
        net=net.replace('Vtime sense 0 PULSE({BAT} 0 10n 2n 2n 50u 100u)','R1 clk sense 105k\nC1 sense 0 1n\n.ic V(sense)=1.00015 V(clk)=0')
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        for key,digest in [('132','e9cfc3a7587034de3fd4603ca8fd36863ddfd4138c9788b7246cbef9c67f1aba'),('38','3ee500a89fd438a03da61c5b629ebb4680fa7e4f4f2bf4e606494aa71d3a37c4')]:
            n='SN74LVC1G'+key+'.cir'
            data=(models/n).read_bytes()
            assert hashlib.sha256(data).hexdigest()==digest,'TI revision mismatch: '+n
            (p/n).write_bytes(data)
        (p/'run.cir').write_text(net)
        (p/'.spiceinit').write_text('set ngbehavior=ps\n')
        subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL,timeout=60)
        log=(p/'run.log').read_text(errors='replace')
        assert 'aborted' not in log.lower() and 'Error' not in log,log[-400:]
        t,y,clk,inv,drv=np.loadtxt(p/'samples.tsv').T[[0,1,3,5,7]]
    t*=1e9
    assert t[-1]>=84 and np.sum(np.diff((clk>bat/2).astype(int))>0)==1 and drv.min()<.1
    v=1000*(y[0]-y)
    m=f.measure(t,v)
    trace=f.aligned(t,v,m)
    rmse=np.sqrt(np.mean((trace-goal)**2))
    return [*params,*m[:5],y.min()*1000,rmse,1000*(y.max()-y[0])],trace
sys.path.insert(0,str(root.parents[1]/'rev-f/pmt/fit'))
import fit as f
x,goal,previous,simple=np.loadtxt(root.parent/'spice/traces.csv',delimiter=',',skiprows=1).T
goal=-goal
def sweep(cases,filename):
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(sim,cases))
    with (root/filename).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('mode BAT C11_pF Cstray_pF R5 C9_pF swing_mV FWHM_ns lead_ns recovery_ns charge_pC peak_mV RMSE_mV rebound_mV'.split())
        for r,t in results:w.writerow([round(float(z),5) if isinstance(z,(float,np.floating)) else z for z in r])
    return results
if __name__=='__main__':
    cases=[('forced',3,c,s,470,10) for c,s in itertools.product([8.2,15,22,27,33,39,47],[.001,3,6])]
    cases+=[('feedback',3,8.2,.001,470,10)]
    sweep(cases,'initial.csv')

    cases=[('forced',b,c,s,470,10) for b,c,s in itertools.product([2.7,3,3.2],[8.2,18,22],[.001,3,6])]
    cases+=[('feedback',3,22,3,470,10)]
    result=sweep(cases,'supply.csv')
    np.savetxt(root/'profiles.csv',np.c_[x,-goal,simple,-result[10][1],-result[13][1],-result[16][1]],delimiter=',',header='ns,PM4_mV,prior_model_mV,TI_8p2_mV,TI_18p_mV,TI_22p_mV',comments='',fmt='%.6f')
    sweep([('feedback',3,18,3,470,10),('forced',3,18,3,470,10)],'feedback.csv')
