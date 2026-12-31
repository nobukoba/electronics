from stable_alt import *
from stable_noise import simulate
from simulate import run
from itertools import product
def resolution(label):
    tasks=[]
    for val in [3.9,2.2]:
        key='S' if val==3.9 else 'G'
        for lab,j,z,_ in evaluate(label,key,c9(val),[3,18,7,28],True):
            if j[2]!=key and z==50:continue
            tasks.append((label,j,z,2))
    batch('resolution-'+label,tasks)
def release():
    s=(out/'Y1G/Y1G.cir').read_text()
    old=(dest/'Y1S/Y1S.cir').read_text()
    assert s==old.replace('Rev Y1S','Rev Y1G').replace('rC9 vp 3.9p','rC9 vp 2.2p')
    s=s.replace('.include coil68.inc',component(68)[0])
    assert s.count('Cinstrument front vp 5p')==1
    direct=run(('release',{}),netlist=s)
    s=s.replace('Cinstrument front vp 5p\n','')
    m,t,v=run(('release',{}),line=(1,50,5),netlist=s)
    assert np.allclose(direct,m)
    assert np.isfinite(m).all() and len(events(t,v,10))==1
    assert abs(m[0]-799.22)<.05 and abs(m[1]-3.46)<.01
    np.savetxt(out/'release.csv',np.array([[-m[0],m[1],m[5],m[6],*measure(t,v)[:7]]]),delimiter=',',header='peak_mV,width_ns,positive_mV,Q1_mA,delay_ns,relative_ns,below_ns,down_mV_ns,up_mV_ns,span9_11_ps,low_after_reset_mV',comments='')
if __name__=='__main__':
    release()
    simulate('grid20_1020',True)
    resolution('seven')
