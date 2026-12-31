from y3_train import *
import y3_train as tr
def retry(s,**kwargs):
    # Limit timestep independently and suppress repeated T-line breakpoint scheduling.
    s=re.sub(r'(?m)^(Tcable .*)$',r'\1 REL=2 ABS=1',s).replace('reltol=.001','reltol=.003 trtol=7')
    return simulate(s,**kwargs)
tr.simulate=retry
if __name__=='__main__':
    for res in [15,10]:
        tr.std=(*std[:7],res,*std[8:])
        with ThreadPoolExecutor(3) as pool,(dst/f'retry{res}.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(next(csv.reader((dst/'train.csv').open())))
            for rows in pool.map(guarded,[(t,3,2.5,3) for t in (25,0,70)]):w.writerows(rows);f.flush()
