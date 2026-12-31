# Snap the short branch and retain the disk's area to first order on the existing grid.
def snap(x,y):
 return tuple(float(mesh[k][np.argmin(abs(mesh[k]-v))]) for k,v in zip('xy',[x,y]))
with open(path/'snapped.csv','w',newline='') as fp:
 wr=csv.writer(fp);wr.writerow('ref net px py ax ay'.split())
 for r in csv.DictReader(open(root/'pads.csv')):
    ref,n=r['ref'],r['net']
    x,y,u,v,diam,width=map(float,list(r.values())[2:])
    px,py=snap(x,y);ax,ay=snap(u,v)
    wr.writerow([ref,n,px,py,ax,ay])
    th=np.arange(32)*2*np.pi/32
    pec.AddPolygon(points=[x+diam/2*np.cos(th),y+diam/2*np.sin(th)],norm_dir='z',elevation=0,priority=11)
    # Retain at least a connected cross on coarser cells.
    for k,h in enumerate([x,y]):
        vs=mesh['xy'[k]]
        ids=[np.argmin(abs(vs-(h+offset))) for offset in (-diam/2,diam/2)]
        if ids[0]==ids[1]:
            i=ids[0]
            if vs[i]>h:ids[0]-=1
            else:ids[1]+=1
        a,b=vs[ids]
        if k==0:slab(a-.01,b+.01,py-.01,py+.01,0)
        else:slab(px-.01,px+.01,a-.01,b+.01,0)
    t=np.arctan2(v-y,u-x);a,b=-np.sin(t)*width/2,np.cos(t)*width/2
    pec.AddPolygon(points=[[x+a,u+a,u-a,x-a],[y+b,v+b,v-b,y-b]],norm_dir='z',elevation=0,priority=11)
    last=(px,py)
    for frac in np.linspace(0,1,61):
        nxt=snap(x+frac*(u-x),y+frac*(v-y))
        if nxt!=last:
            x0,y0=last;x1,y1=nxt
            slab(min(x0,x1)-.01,max(x0,x1)+.01,min(y0,y1)-.01,max(y0,y1)+.01,0)
            last=nxt
    if n=='GND':
        box([ax-.05,ay-.05,-.21],[ax+.05,ay+.05,0])
    elif mode!='floating':
        # Effective local AC termination at branch root. Short copper on board otherwise unchanged.
        ret=cs.AddLumpedElement(ref+'_return',ny=2,caps=True,LEtype=1)
        ret.SetInductance(.8e-9)
        ret.SetResistance(5.5 if n=='VSW' else .5)
        ret.SetCapacity(5e-9 if n=='VREF' else 4.7e-6)
        ret.AddBox([ax,ay,-.21],[ax,ay,0],priority=19)
        if mode=='loaded':
            pr=cs.AddLumpedElement(ref+'_tip',ny=2,caps=True,C=10e-12)
            pr.AddBox([px,py,-.21],[px,py,0],priority=19)
