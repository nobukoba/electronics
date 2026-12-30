# Rev S unmodified PCB load assumptions, add same series inductance for comparison.
from pathlib import Path
exec((Path(__file__).with_name('check.py')).read_text().split("with (root/")[0])
def deck(*args,**kw):
    s=(root.parents[1]/'rev-s/spice/regulated.cir').read_text()
    return s
with (root/'fine.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('cell_V cable_m Rbat layout pkg_nH unused step_ps VIN_start Vreg_start Vreg_min U3_mA time_over_50mA_ns peak_mV width_ns'.split())
    with run.ThreadPoolExecutor(4) as pool:
        for row in pool.map(lambda l:simulate(3,0,15,'Rev-S',l,0,5),[.01,.25,.5,1,2]):
            w.writerow(row)
