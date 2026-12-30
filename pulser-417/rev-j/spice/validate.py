import tune as t
import numpy as np
from itertools import product
chosen=(560,120,10,3.9,22)
if __name__=='__main__':
    a=np.vstack([np.loadtxt(t.root/f,delimiter=',',skiprows=1) for f in ['screen.csv','extended.csv']])
    a=a[(a[:,-1]<=3)&(abs(a[:,9]-100)<=3)]
    assert tuple(a[np.argmin(a[:,-2]),:5])==chosen
    t.source=(t.root/'supply.cir').read_text()
    (t.root/'selected.cir').write_text(t.deck(chosen))
    t.sweep([(v,b,l,s,e) for v,b,l,s,e in product([t.initial,chosen],[2.7,3,3.2],[1,2,3],[3],[1])]+[(v,3,2,s,e) for v,s,e in product([t.initial,chosen],[1,3,6],[.5,1.5])],'ports.csv')
    y=[t.sim((v,))[1] for v in [t.initial,chosen]]
    np.savetxt(t.root/'profiles.csv',np.c_[t.x,-t.goal,-y[0],-y[1]],delimiter=',',header='ns,PM4_mV,original_mV,selected_mV',comments='',fmt='%.6f')
    delta=np.array([5.6,1.2,.5,.25,1.1])
    t.sweep([(chosen+delta*sign,b,2,3,1) for b in [3,2.7,3.2] for sign in product([-1,1],repeat=5)],'corners.csv')