from receiver_test import *
from timing_mc import varied
from corners import cases as corners
def stress():
    for length in (1,2):
        for step in (2,5):
            yield 'resolution',length,2,50,50,step,{}
    for length in (1,2):
        for z in (48,52):
            for cap in (0,2,5):
                yield 'line',length,cap,50,z,10,{}
    for name,d in list(corners())[2:9]:
        yield name,1,2,50,50,10,d
    for name,d in varied():
        if name.startswith('22000'):
            term=d.pop('Rscope',50)
            yield name[5:],1,2,term,50,10,d
def supply():
    # Keep the trigger's high level near the simplified regulator output.
    from receiver_test import circuit
    for volts,r in itertools.product([3.2,3,2.8,2.65,2.6,2.55,2.5,2.4],[15,80]):
        net=circuit.replace('BAT=3',f'BAT={volts}').replace('Rb cell raw 15',f'Rb cell raw {r}').replace('Vtime sense 0 PULSE(2.5 0','Btime sense 0 V=v(vp)*v(trig)\nVinput trig 0 PULSE(1 0')
        m,t,v=run(('battery',{}),line=(1,50,0),netlist=net)
        t-=t[v.argmin()]
        yield [volts,r,*np.round([-m[0],m[1],m[4],m[5],min(v[(t>=15)&(t<50)])],6),*[len(events(t,v,k))-1 for k in (5,10,20)]]
if __name__=='__main__':
    report(list(stress()),'stress')
    with (dest/'battery.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('battery_V source_ohm peak_mV width_ns reversal_mV positive_mV min15_50_mV extra5 extra10 extra20'.split())
        for row in supply():w.writerow(row);f.flush()
