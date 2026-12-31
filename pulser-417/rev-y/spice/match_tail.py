from match_check import *
folder=out/'Y1M'
s=net(*selected)
assert s==(folder/'Y1M.cir').read_text()
with (folder/'tail.csv').open('w',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow('end_ns peak_mV width_ns Q1_mA extra10 late_start_ns min_mV max_mV'.split())
    m,t,v=run(('late',dict(long=True)),line=(1,50,2),netlist=s)
    t-=t[v.argmin()]
    for start in (15,50,100,500,1000):
        w.writerow(rounded([t[-1],-m[0],m[1],m[6],len(events(t,v,10))-1,start,min(v[t>=start]),max(v[t>=start])]))
