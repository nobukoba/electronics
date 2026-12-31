"""Check electrical paths on the PEC grid. Report lost stubs separately."""
from whole import solve,np,here
from collections import deque
import csv
def search(m,seed,num):
    assert m[seed]==num
    visited={seed};q=deque([seed])
    while q:
        a=q.popleft()
        for d in range(3):
            for s in (-1,1):
                b=list(a);b[d]+=s;b=tuple(b)
                if b not in visited and 0<=b[d]<m.shape[d] and m[b]==num:
                    visited.add(b);q.append(b)
    return visited
def check(h,fix):
    c,m,x,y,z,k,j,i=solve(h,3.2,ports=True,stubs=fix)
    center=np.argmin(abs(z-.48))
    land=np.argmin(abs(x-6.6))
    for net,offset,reach in [(2,0,0),(3,round(2/h),round(1.2/h))]:
        seen=search(m,(i,j+offset,center),net)
        assert all((u,j+reach,k) in seen for u in range(land-1,land+2))
        if fix and net==2:assert len(seen)==np.sum(m==net)
        remaining=m==net
        remaining[tuple(np.array(list(seen)).T)]=False
        while remaining.any():
            seed=tuple(np.argwhere(remaining)[0])
            island=search(m,seed,net)
            coords=tuple(np.array(list(island)).T)
            remaining[coords]=False
            values=np.array([x[coords[0]],y[coords[1]],z[coords[2]]])
            yield [h,net,len(seen),np.sum(m==net),len(island),*np.round(values.min(1),3),*np.round(values.max(1),3)]
        if len(seen)==np.sum(m==net):yield [h,net,len(seen),len(seen),0,*(['']*6)]
if __name__=='__main__':
    for fix,filename in [(False,'connect.csv'),(True,'connected.csv')]:
        with (here/filename).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('h_mm net2OUT_3SHIELD main_nodes total_nodes island_nodes xmin ymin zmin xmax ymax zmax'.split())
            for h in (.2,.16):w.writerows(check(h,fix))
