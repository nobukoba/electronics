"""Uniform trace reference sections for Y1G. Not the J1 end-to-end impedance."""
from field import solve, csv, here
from math import sqrt


def study():
    for name,w in [('branch',.20),('collector',.30),('out',.55)]:
        for i,width,t,dk,cu in [('nom',w,1.6,4.3,.035),('narrow',.8*w,1.6,4.3,.035),
                                ('wide',1.2*w,1.6,4.3,.035),
                                ('all0',.8*w,1.76,4.,.030),('all1',1.2*w,1.44,4.6,.040)]:
            layers = [[('SHIELD',-6.,6.)],[('OUT',-width/2,width/2)]]
            def cap(er):
                return solve(layers,er,.01,thickness=t-2*cu,cu=cu)[0]
            l = 1/(299792458**2*cap(1.))
            c = cap(dk)
            yield [name,i,width,t,dk,cu,c*1e9,l*1e6,sqrt(l/c),sqrt(l*c)*1e9]


if __name__=='__main__':
    with (here/'fab-section.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('trace case width_mm board_mm dk copper_mm pF_mm nH_mm ohm ps_mm'.split())
        for r in study():
            w.writerow(r[:2]+[round(v,8) for v in r[2:]])
            f.flush()
