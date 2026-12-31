from y3_train import *
import y3_train as tr
tr.std=(*std[:7],15,*std[8:])
def window(s,**kwargs):
    s=re.sub(r'(?m)^(Tcable .*)$',r'\1 REL=2 ABS=1',s).replace('reltol=.001','reltol=.003 trtol=7')
    s=s.replace('.tran 3n 235u 0 3n', '''Vgrid grid 0 pulse(0 1 99.74u 5p 5p 5p 20p)
Rgrid grid 0 1k
.tran 3n 99.94u 99.73u 3n''')
    kwargs['stop']=99.94e-6
    return simulate(s,**kwargs)
tr.simulate=window
if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool,(dst/'window15.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(next(csv.reader((dst/'train.csv').open())))
        for rows in pool.map(guarded,[(t,3,v,3) for t,v in [(25,2.5),(0,2.5),(70,2.5),(25,2.456),(25,2.25)]]):w.writerows(rows);f.flush()
