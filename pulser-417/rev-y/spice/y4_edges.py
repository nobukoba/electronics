from y4_local import *
def check(job):
    j,p,method,step=job
    _,l,z,t,q,i,b,v,_,_=cases[j]
    src=with_local(l,i,b,v,(dst/'0.2.inc').read_text()).replace('Cinstrument front vp 5p',f'Cinstrument front vp {p}p')
    tm,a,g,r,be,cur,rb=probe((t,q,z,method),step,src,False,'internal')
    edges=lambda x: np.where(np.diff((x>0).astype(int))==1)[0]+1
    ups=edges(g-r/2)
    return [*job,len(ups),' '.join(f'{tm[k]:.5f}' for k in ups),len(edges(be-500)),len(edges(-10-a)),a.min(),g[tm>80].max()]
if __name__=='__main__':
    with (dst/'local0.2.csv').open() as f:
        jobs=[(int(row['idx']),int(row['pF']),m,h) for row in csv.DictReader(f) if row['drives']!='1' for m,h in [('trap',int(row['requested_ps'])),('trap',2),('gear',5)]]
    batch('../Y4/board/edges.csv',check,jobs,'idx pF method ps drives times_ns be500 hits min_mV logicAfter80_mV')
