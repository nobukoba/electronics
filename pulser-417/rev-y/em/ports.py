from whole import solve,here,ct,np,sys
def run(h):
    lemo="--lemo" in sys.argv
    c,metal,x,y,z,bot,axis,face=solve(h,3.2,ports=True,stubs=True,lemo=lemo)
    if lemo:
        from connect_sma import search
        z0=np.argmin(abs(z-3.5))
        for n,j in [(2,axis),(3,axis+round(2/h))]:
            seen=search(metal,(face,j,z0),n)
            print(n,len(seen),np.sum(metal==n))
            assert len(seen)>=np.sum(metal==n)-2
    m=metal.shape
    paths=[]
    offsets=[0]
    def path(i,j,k,dim,sign,distance,w):
        assert metal[i,j,k]==2
        q=[i,j,k]
        for _ in range(round(distance/h)):
            r=q.copy()
            r[dim]+=sign
            coord=q if sign>0 else r
            index=np.ravel_multi_index((dim,*coord),c.shape)
            if c.flat[index]>0:paths.append((index,w*sign))
            q=r
            if metal[tuple(q)]==3:break
        assert metal[tuple(q)]==3 and len(paths)>offsets[-1],q
    i=np.argmin(abs(x-6.6))
    for j in range(i-1,i+2):path(j,axis,bot,1,1,1.4,1/3)
    offsets.append(len(paths))
    for dim in (1,2):
        for sign in (-1,1):path(face,axis,np.argmin(abs(z-(3.5 if lemo else .48))),dim,sign,2.1,.25)
    offsets.append(len(paths))
    pos=np.array(offsets+[i for i,w in paths],'i')
    weights=np.array([w for i,w in paths],'f')
    ptr=ct.c_void_p;fn=ct.CDLL(str(here.parent.joinpath(sys.argv[1]).resolve())).scatter
    fn.argtypes=[ptr]*3+[ct.c_int]*4+[ptr,ptr,ct.c_int,ptr,ct.c_int];fn.restype=None
    t=np.arange(0,1020,.54*h/.299792458)
    wave=np.exp(-.5*((t-105)/21)**2).astype('f')
    allv=[t,wave]
    for drive in range(2):
        a=np.zeros((6,*m),'f');out=np.zeros((len(t),2),'f')
        print('start',h,m,offsets,drive,flush=True)
        fn(a.ctypes.data,c.ctypes.data,weights.ctypes.data,*m,len(t),wave.ctypes.data,pos.ctypes.data,len(paths),out.ctypes.data,drive)
        assert np.isfinite(a).all() and abs(a).max()<10
        allv.extend(out.T)
        print('end',out.max(0),out.sum(0)/wave.sum(),abs(out[-200:]).max(),flush=True)
        if drive==0:np.savetxt(here/f'partial{h}.tmp',np.column_stack(allv))
    np.savetxt(here/((('lemo' if lemo else '')+f'ports{h}.csv')),np.column_stack(allv),delimiter=',',header='ps,source_V,V1_drive1,V2_drive1,V1_drive2,V2_drive2',comments='',fmt='%.9g')
    (here/f'partial{h}.tmp').unlink()
if __name__=='__main__':
    for h in map(float,[s for s in sys.argv[2:] if s!='--lemo']):run(h)
