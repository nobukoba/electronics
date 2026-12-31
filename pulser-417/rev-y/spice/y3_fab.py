from y3_fields import *
def evaluate(job):
    corner,j=job
    c=cases[j]
    _,l,z,t,q,i,b,v,step,r=c
    block=(dst/(corner+'.inc')).read_text()
    src=net(std,3,i,'fabHighZ' if corner=='thin' else 'fabLowZ',v,block)
    tm,y,g,rail=probe((t,q,z,'gear'),10,src,False,'wave')
    return [corner,j,*metrics(tm,y),sum((g[1:]>rail[1:]/2)&(g[:-1]<=rail[:-1]/2))]
if __name__=='__main__':
    import multi_fit as mf
    for corner in ('wide','thin'):
        if '--saved' in sys.argv:continue
        raw=np.load(Path(os.environ['Y3_WORK'])/'em'/(corner+'.npz'))['raw']
        assert raw.shape[1]==51 and raw[-1,0]>1019 and np.isfinite(raw).all()
        s=mf.extract(raw,7,1020)
        inc,fit=mf.synth(s,7)
        assert max(np.linalg.svd(fit,compute_uv=False)[:,0])<1.000001
        (dst/(corner+'.inc')).write_text(inc)
        mf.folder=dst
        mf.touch(corner,s)
    jobs=[(c,j) for c in ('wide','thin') for j,x in enumerate(cases[:103]) if x[1]==3]
    batch('../Y3/fab.csv',evaluate,jobs,'corner idx '+fields+' v25 v100 tail absolute late drives')
