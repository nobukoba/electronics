from y2_validate import *
from stable_noise import bandlimited
rows=list(matrix())
def check(idx):
    rx,l,z,t,q,i,b,v,step,r=rows[idx]
    s=circuit(rx,l,i,b,v,r)
    tm,y,logic,rail=probe((t,q,z,'gear'),2,s,False,'wave')
    on=logic>rail/2
    edges=tm[1:][on[1:]!=on[:-1]]
    grid=np.arange(0,160,.01)
    val=np.interp(grid,tm,y)
    n=bandlimited(417+idx,128,len(grid),.01,.5)
    fails=[]
    for rms in [.25,.5,1.]:
        below=val+n*rms < -10
        fails.append(np.count_nonzero(np.count_nonzero(below[:,1:]&~below[:,:-1],axis=1)!=1))
    if idx in (9,45,112,148):
        u=tm-tm[y.argmin()]
        x=np.arange(-500,12001)/100
        np.savetxt(out/f'wave{idx}.csv',np.c_[x,np.interp(x,u,y)],fmt=['%.2f','%.5f'],delimiter=',',header='ns,absolute_mV',comments='')
    return [idx,*metrics(tm,y),*fails,' '.join(f'{e:.5f}' for e in edges)]
if __name__=='__main__':
    cases=list(csv.DictReader(open(out/'validation.csv')))
    assert len(cases)==206
    selected=sorted({9,45,52,64,82,112,148}|{j for j,e in enumerate(cases) if int(e['drives'])!=1})
    batch('stress.csv',check,selected,'idx '+fields+' v25 v100 tail absolute late fail025 fail050 fail100 drive_edges_ns')

    batch('stress_rx.csv',check,[192,161,151,155,167,185],'idx '+fields+' v25 v100 tail absolute late fail025 fail050 fail100 drive_edges_ns')
