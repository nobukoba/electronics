from y3_train import *
import y3_train as tr
tr.std=(*std[:7],15,*std[8:])
def sample(job):
    def local_sim(s,**kwargs):
        s=re.sub(r'(?m)^(Tcable .*)$',r'\1 REL=2 ABS=1',s).replace('reltol=.001','reltol=.003 trtol=7')
        t,_,_,clk,_,_=simulate(s,**kwargs)
        start=t[np.flatnonzero((clk[:-1]<job[2]/2)&(clk[1:]>=job[2]/2))[0]+1]
        before,after=start-25e-9,start+165e-9
        s=s.replace('.tran 3n 235u 0 3n',f'''Vgrid grid 0 pulse(0 1 {before} 15p 15p 15p 60p)
Rgrid grid 0 1k
.tran 3n {after} {before-1e-9} 3n''')
        kwargs['stop']=after
        return simulate(s,**kwargs)
    tr.simulate=local_sim
    return guarded(job)
if __name__=='__main__':
    import sys
    v=float(sys.argv[1])
    with (dst/f'rail{v}.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(next(csv.reader((dst/'train.csv').open())))
        w.writerows(sample((25,3,v,3)))
