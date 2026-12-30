from optimize import *
def varied(v,bat,*args):
    loss,cp,pad=args
    return deck(v,step=5).replace('mid 2.86',f'mid {loss}').replace('mid 0.095p',f'mid {cp}p').replace('0.35n',f'{pad}n')
run.deck=varied
rows=[(chosen,3,*v) for v in itertools.product([.46,2.86,5],[.06,.095,.15],[.05,.35,.65])]
with (root/'loss.csv').open('w',newline='') as f,run.ThreadPoolExecutor(5) as pool:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('loss_ohm parallel_pF pad_nH peak_mV width_ns fall_ns recovery_ns charge_pC RMSE_mV reverse_mV crosses'.split())
    for row,(m,_) in zip(rows,pool.map(run.sim,rows)):
        w.writerow([*row[2:],*np.round(m,6)])
