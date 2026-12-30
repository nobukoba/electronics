from opt import *
nom=(0,22000,10,27,22,82,10,27,1000,10,0,1,.15)
def verify(name,cases):
    with (here/name).open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('layout step_ps cell reg pkg_nH pin_pF unused R6 C9 C10 R9 L1 C12 L2 R10 C14 k loss2 cp2 peak_mV width_ns fall_ns recovery_ns charge_pC rmse_mV U3_mA reverse_mV rebound_mV'.split())
        for case,(m,y) in zip(cases,pool.map(simulate,cases)):
            kind,v,layout,*params=case
            w.writerow([layout,*params,*v,*np.round(m,6)]);f.flush()
            if kind=='save':
                x,g,rc,rlc=np.loadtxt(here.parents[1]/'rev-u/spice'/(layout+'.csv'),delimiter=',',skiprows=1).T
                assert np.allclose(x,run.x) and np.allclose(g,-run.goal,atol=.001)
                np.savetxt(here/(layout+'.csv'),np.c_[x,g,rlc,-y],delimiter=',',comments='',header='ns,PM4_mV,U_RLC_mV,V_mV',fmt='%.6f')
if __name__=='__main__':
    cases=[('save',nom,l,2,3,2.5,1,.55) for l in ('direct','shared','field')]
    cases+=[('test',nom,'direct',ps,b,2.5,l,c) for ps,b,l,c in [(1,3,1,.55),(5,3,1,.55),(5,2.5,1,.55),(5,3,.25,.8),(5,3,.5,.55),(5,3,2,.55)]]
    verify('results.csv',cases)
    cases=[('test',nom[:10]+(k,r,c),'direct',5,3,2.5,1,.55) for k,r,c in itertools.product([-.2,-.1,0,.1,.2],[.3,1,1.86],[.10,.15,.22])]
    verify('coupling.csv',cases)
