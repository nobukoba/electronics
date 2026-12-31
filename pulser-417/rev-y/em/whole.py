"""Full-sized Rev Y, SMA reverse pulse diagnostic. Run compact/build.py first."""
import ctypes as ct,sys,csv
from cap import *
here=Path(__file__).resolve().parent
def resin(x,y,z,mode='sma'):
    # Ray cast along X with tiny offset away from vertex coincidences.
    solid=np.zeros((len(x),len(y),len(z)),bool)
    for name in ('base','lid'):
        f=here.parent/'compact'/'fit'/(name+'-'+mode+'.stl')
        m=np.fromfile(f,dtype=[('n','<3f4'),('v','<f4',(3,3)),('attr','<u2')],offset=84)['v'].astype(float)
        m-=[1.6,1.6,5.1]
        cuts=np.zeros_like(solid)
        for a,b,c in m:
            u=b-a;v=c-a
            det=u[1]*v[2]-u[2]*v[1]
            if abs(det)<1e-10:continue
            yy=y+.000037;zz=z+.000013
            j=np.flatnonzero((yy>=min(a[1],b[1],c[1]))&(yy<=max(a[1],b[1],c[1])))
            k=np.flatnonzero((zz>=min(a[2],b[2],c[2]))&(zz<=max(a[2],b[2],c[2])))
            if not j.size*k.size:continue
            Y=yy[j,None]-a[1];Z=zz[k]-a[2]
            r=(Y*v[2]-Z*v[1])/det;s=(Z*u[1]-Y*u[2])/det
            p,q=np.where((r>=0)&(s>=0)&(r+s<=1))
            i=np.searchsorted(x,a[0]+r[p,q]*u[0]+s[p,q]*v[0])
            cuts[i,j[p],k[q]]^=True
        mask=np.bitwise_xor.accumulate(cuts.view('u1'),axis=0).astype(bool)
        assert not mask[-1].any()
        solid|=mask
    return solid

def solve(h,plastic,margin=5,ports=False,stubs=False,lemo=False,board=1.6,dk=4.3,width_scale=1.):
    ix=lambda a:round(a/h)
    x=np.arange(-ix(9.5+margin if ports else 13),ix(32.75+margin)+1)*h
    y=np.arange(-ix(14.7+margin),ix(14+margin)+1)*h+13.1
    z=np.arange(-ix(5.1+margin),ix((8.75 if lemo else 6.3)+margin)+1)*h
    X=x[:,None,None];Y=y[None,:,None];Z=z[None,None,:]
    m=tuple(map(len,(x,y,z)))
    er=np.ones(m,'f');metal=np.zeros(m,'u1')
    if plastic:
        case=resin(x,y,z,'lemo' if lemo else 'sma')
        print('resin mm3',case.sum()*h**3,flush=True)
        er[case]=plastic
    er[(X>=0)&(X<=31.15)&(Y>=0)&(Y<=25.5)&(Z>=-board-1e-8)&(Z<=0)]=dk
    idx=lambda arr,p:int(np.argmin(abs(arr-p)))
    top=idx(z,0);bot=idx(z,-board);axis=idx(y,13.1)
    with ZipFile(here.parent/'gerber/PP417-Y-single-DRAFT.zip') as f:
        data=f.read(next(n for n in f.namelist() if n.endswith('gbl'))).decode()
        drill=f.read(next(n for n in f.namelist() if n.endswith('-PTH.drl'))).decode()
    names={'OUT':2,'SHIELD':3}
    for n in sorted(set(re.findall(r'%TO.N,([^*]+)',data))):names.setdefault(n,len(names)+4)
    for ext,k in [('gtl',top),('gbl',bot)]:
        a=copper(ext,h/4,2001,names,(12,13.1),width_scale)
        metal[:,:,k]=a[np.ix_(1000+np.rint((y-13.1)*4/h).astype(int),1000+np.rint((x-12)*4/h).astype(int))].T
    if stubs:
        # Preserve 6-neighbour continuity along the actual 0.20 mm OUT
        # centre lines (design/board.py, coordinates converted to Gerber).
        routes=[[(5.44,13.1),(5.44,9.4),(5.05,8.9),(4.05,8.9)],
                [(5.44,9.4),(6,8.95),(6,7.1),(6.45,6.65),(7.15,6.65)]]
        for route in routes:
            last=None
            for a,b in zip(route,route[1:]):
                for u,v in np.linspace(a,b,251):
                    i,j=idx(x,u),idx(y,v)
                    if last and i!=last[0] and j!=last[1]:
                        assert metal[i,last[1],bot] in (0,2)
                        metal[i,last[1],bot]=2
                    assert metal[i,j,bot] in (0,2),(u,v,metal[i,j,bot])
                    metal[i,j,bot]=2
                    last=i,j
    for a,b in re.findall(r'X([.0-9]+)Y([.0-9]+)',drill):
        u,v=float(a),float(b)
        i,j=idx(x,u),idx(y,v)
        net=metal[i,j,top]
        assert net==metal[i,j,bot] and net>0,(a,b,net,metal[i,j,bot])
        rad=.425 if abs(v-13.1)<.01 or abs(abs(v-13.1)-2.54)<.01 else .15
        metal[((X-u)**2+(Y-v)**2<rad**2)&(Z>=-board-1e-8)&(Z<=0)]=net
        metal[i,j,bot:top+1]=net
    # PEC hardware and separated battery terminals
    for u in (2.4,28.75):
        for v in (2.4,23.1):
            r2=(X-u)**2+(Y-v)**2
            er[(r2<1.15**2)&(Z>=-board-1e-8)&(Z<=0)]=1
            metal[(r2<1)&(Z>=-4.5)&(Z<=5.5)]=32
            metal[(r2<4)&(((Z>4.6)&(Z<=5.5))|((Z>=-4.6)&(Z<-3)))]=32
    r2=(X-18.5)**2+(Y-13.25)**2
    metal[(r2<100)&(Z>=.4)&(Z<=3.2)]=33
    metal[(r2<8**2)&(Z>.01)&(Z<.35)]=34
    metal[(abs(X-18.5)<=3)&(abs(Y-13.25)<11)&(Z>3.19)&(Z<=3.5)]=33
    if lemo:
        assert ports
        # Surrogate elbow, not a manufacturer model. 0.7 mm contact and
        # ideal 50 ohm PTFE radius ratio, 3.5 mm axis above top copper.
        R=np.sqrt((Y-13.1)**2+(Z-3.5)**2)
        T=np.sqrt((Y-13.1)**2+(X-3.5)**2)
        core=((X<=3.5)&(R<=.35))|((Z>=0)&(Z<=3.5)&(T<=.35))
        ins=((X<=3.5)&(R<=1.17))|((Z>=.1)&(Z<=3.5)&(T<=1.17))
        shell=((X<=3.5)&(R<=3.1))|((abs(X-3.5)<=2.85)&(abs(Y-13.1)<=2.85)&(Z>=.4)&(Z<=6.5))
        metal[shell&~ins]=3
        er[ins]=2.1
        metal[core]=2
        for u in (.96,6.04):
            for v in (10.56,15.64):
                metal[((X-u)**2+(Y-v)**2<=.42**2)&(Z>=0)&(Z<=1)]=3
    else:
        # Effective 50 ohm coax: a=.48, b=1.60, PTFE er=2.1
        R=np.sqrt((Y-13.1)**2+(Z-.48)**2)
        er[(X<0)&(R<1.6)]=2.1
        metal[(X<0)&(R>=1.6)&((R<=2.72)|((X>=-1.5)&(abs(Y-13.1)<3.25)&(abs(Z-.48)<3.25)))]=3
        metal[(X<=2.8)&(R<=.48001)]=2
        for k in (0,-board):
            metal[(X>=-.6)&(X<=4)&(abs(abs(Y-13.1)-2.55)<.45)&(abs(Z-k-(.45 if k==0 else -.45))<.45001)]=3
    if ports:
        face=idx(x,-9.5)
        metal[:face]=0
        er[:face]=1
    c=np.zeros((4,*m),'f')
    for j in range(3):
        neighbor=np.roll(metal,-1,j)
        c[j]=1.08/(er+np.roll(er,-1,j))
        c[j][(metal>0)&(metal==neighbor)]=0
    dist=np.minimum(np.minimum(x[-1]-X,np.minimum(Y-y[0],y[-1]-Y)),np.minimum(Z-z[0],z[-1]-Z))
    if ports:dist=np.minimum(dist,X-x[0])
    c[3]=np.exp(-.38*np.maximum(0,1-dist/3.8)**3)
    if ports:return c,metal,x,y,z,bot,axis,face
    phi=np.log(1.6/np.clip(R[0],.48,1.6))/np.log(1.6/.48)
    src=np.array([phi-np.roll(phi,-1,j) for j in [0,1]],'f')
    pos=[]
    for u,v,k in [(6.6,1.2,bot),(-8,2,idx(z,.48)),(2.2,1.4,top)]:
        i,j=idx(x,u),idx(y,13.1+v)
        assert metal[i,axis,k]==2 and metal[i,j,k]==3,(u,metal[i,axis,k],metal[i,j,k])
        pos.append([np.ravel_multi_index((i,q,k),m) for q in [axis,j]])
    pos=np.array(pos,'i')
    t=np.arange(0,220,.54*h/.299792458)
    wave=np.exp(-.5*((t-44)/10)**2).astype('f')
    a=np.zeros((6,*m),'f');logs=np.zeros((len(t),len(pos)),'f');peak=np.zeros(m[:2],'f')
    ptr=ct.c_void_p;fn=ct.CDLL(str(Path(sys.argv[1]).resolve())).whole
    fn.argtypes=[ptr]*3+[ct.c_int]*4+[ptr,ptr,ct.c_int,ptr,ptr];fn.restype=None
    print(m,len(t),h,plastic,flush=True)
    fn(a.ctypes.data,c.ctypes.data,src.ctypes.data,*m,len(t),wave.ctypes.data,pos.ctypes.data,len(pos),logs.ctypes.data,peak.ctypes.data)
    assert np.isfinite(a).all() and abs(a).max()<10
    return np.c_[t,wave,logs],np.sqrt(peak).T/h,x,y,metal[:,:,bot].T

if __name__=='__main__':
    for h in map(float,sys.argv[2:]):
        results=[]
        for er in (0,3.2):
            data,p,x,y,mask=solve(h,er)
            results.append(data)
            print('C7 max',data[:,2].max(),'at ps',data[data[:,2].argmax(),0],flush=True)
            if er:np.savez(here/f'plane{h}.npz',p=p,x=x,y=y,mask=mask)
        np.savetxt(here/f'whole{h}.csv',np.c_[results[0],results[1][:,2:]],delimiter=',',header='ps,drive,C7_air,coax_air,J1_air,C7_case,coax_case,J1_case',comments='',fmt='%.8g')
