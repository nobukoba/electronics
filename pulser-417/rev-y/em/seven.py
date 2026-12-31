from whole import solve,here,ct,np,sys
def run(h,tag=None,**params):
    c,metal,x,y,z,bot,axis,face=solve(h,3.2,ports=True,stubs=True,**params)
    # Preserve six-neighbor paths on the Yee grid. Include PIN and the other
    # local signal nets when etching has changed the trace raster.
    layer=metal[:,:,bot]
    for code in ((11,17,15,16,6) if tag else (11,)):
        for i,j in np.argwhere(layer==code):
            for dy in (-1,1):
                if layer[i+1,j+dy]!=code or code in (layer[i+1,j],layer[i,j+dy]):continue
                if layer[i+1,j]==0:layer[i+1,j]=code
                else:
                    assert layer[i,j+dy]==0
                    layer[i,j+dy]=code
        for d in [0,1]:
            c[d,:,:,bot][(layer==code)&(np.roll(layer,-1,d)==code)]=0
    m=metal.shape
    paths=[]
    offsets=[0]
    def path(i,j,k,dim,sign,distance,w):
        assert metal[i,j,k] in (2,6,11,15,16,17)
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
        for sign in (-1,1):path(face,axis,np.argmin(abs(z-.48)),dim,sign,2.1,.25)
    offsets.append(len(paths))
    from connect_sma import search
    ground=search(metal,(face,axis+round(2/h),np.argmin(abs(z-.48))),3)
    for net,u,v in [(15,8.5,14.35),(16,11.05,11.75),(6,9.35,10.4),(11,11.05,8.7),(17,12.85,14.44)]:
        cells=np.argwhere(metal[:,:,bot]==net)
        allnet=search(metal,(*cells[0],bot),net)
        print(net,len(cells),len(allnet),flush=True)
        assert len(cells)==len(allnet)
        choices=[]
        for i,j in cells:
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                r=1
                while metal[i+dx*r,j+dy*r,bot]==0:r+=1
                if (i+dx*r,j+dy*r,bot) in ground and r>=2:
                    choices.append((np.hypot(x[i]-u,y[j]-v)+r*h,i,j,dx,dy,r))
        _,i,j,dx,dy,r=min(choices)
        print('port',net,x[i],y[j],dx,dy,r,flush=True)
        path(i,j,bot,int(dx==0),dx+dy,h*r,1.)
        offsets.append(len(paths))
    assert len(set(i for i,w in paths))==len(paths)
    pos=np.array(offsets+[i for i,w in paths],'i')
    weights=np.array([w for i,w in paths],'f')
    ptr=ct.c_void_p;fn=ct.CDLL(str(here.parent.joinpath(sys.argv[1]).resolve())).scatter
    fn.argtypes=[ptr]*3+[ct.c_int]*4+[ptr,ptr,ct.c_int,ptr,ct.c_int];fn.restype=None
    t=np.arange(0,1020,.54*h/.299792458)
    wave=np.exp(-.5*((t-105)/21)**2).astype('f')
    allv=[t,wave]
    for drive in range(7):
        a=np.zeros((6,*m),'f');out=np.zeros((len(t),7),'f')
        print('start',h,m,offsets,drive,flush=True)
        fn(a.ctypes.data,c.ctypes.data,weights.ctypes.data,*m,len(t),wave.ctypes.data,pos.ctypes.data,len(paths),out.ctypes.data,drive)
        assert np.isfinite(a).all() and abs(a).max()<10
        allv.extend(out.T)
        print('end',out.max(0),out.sum(0)/wave.sum(),abs(out[-200:]).max(),flush=True)
        np.savez(here/(f'seven{h}.npz' if not tag else f'{tag}.npz'),raw=np.column_stack(allv))
if __name__=='__main__':
    if sys.argv[2]=='fab':
        for name,b,dk,w in [('fabHighZ',1.8,4.,.8),('fabLowZ',1.4,4.6,1.2)]:
            run(.2,name,board=b,dk=dk,width_scale=w)
    else:run(float(sys.argv[2]))
