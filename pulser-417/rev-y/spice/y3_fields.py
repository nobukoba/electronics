"""Y3-only fields. Call once per mesh after all seven sources finish."""
from y3 import *
from y3_std import std
import multi_fit as mf
from stable_noise import bandlimited
import shutil

def extract_grid(label):
    source=Path(os.environ['Y3_WORK'])/'em'/('seven'+label+'.npz')
    raw=np.load(source)['raw']
    assert raw.shape[1]==51 and raw[-1,0]>1019 and np.isfinite(raw).all()
    assert abs(raw[1,0]-.54*float(label)/.299792458)<1e-5
    s=mf.extract(raw,7,1020)
    early=mf.extract(raw,7,760)
    mf.folder=dst
    mf.touch(label,s)
    inc,fit=mf.synth(s,7)
    sig=lambda a:np.linalg.svd(a,compute_uv=False)[:,0]
    mx=lambda a:np.abs(a).max((1,2))
    assert max(sig(fit))<=1.000001
    diag=np.c_[mf.freq,sig(s),sig(fit),mx(s-early),mx(s-fit),abs(s[:,1,0]-fit[:,1,0]),abs(s[:,1,0])]
    np.savetxt(dst/(label+'-fit.csv'),diag,delimiter=',',header='Hz,raw,passive,window,max_error,S21_error,S21_abs',comments='',fmt='%.9g')
    (dst/(label+'.inc')).write_text(inc)
    print(label,diag.max(0),flush=True)
    return inc

cases=list(matrix())
def run(job):
    j,p,bat,esr=job
    _,l,z,t,q,i,b,v,step,r=cases[j]
    # Reuse the local base/gate parasitic corners but replace all 7 port elements.
    src=net(std,l,i,b,v,block)
    src=src.split('* 50 ohm S fit')[0]+block+'Tcable'+src.split('Tcable')[1]
    assert src.count('Tcable')==1 and src.count('R13 pz')==1
    src=src.replace('Cinstrument front vp 5p',f'Cinstrument front vp {p}p')
    src=src.replace('.param BAT=3',f'.param BAT={bat}').replace('Rb cell raw 15',f'Rb cell raw {esr}')
    if bat!=3:
        src=src.replace('PULSE(2.5 ',f'PULSE({min(bat-.05,2.5)} ')
    tm,y,g,rail=probe((t,q,z,'gear'),step,src,False,'wave')
    a=metrics(tm,y)
    on=g>rail/2
    up=np.count_nonzero(on[1:]&~on[:-1])
    grid=np.arange(0,160,.02)
    val=np.interp(grid,tm,y)
    noise=bandlimited(1470+j,64,len(grid),.02,.5)
    bad=[]
    for rms in (.25,.5,1):
        low=val+noise*rms < -10
        bad.append(np.count_nonzero(np.count_nonzero(low[:,1:]&~low[:,:-1],axis=1)!=1))
    if j in (9,45,52) and p==5 and bat==3:
        u=tm-tm[y.argmin()]
        x=np.arange(-500,12001)/100
        np.savetxt(dst/f'{label}-{j}.csv',np.c_[x,np.interp(x,u,y)],delimiter=',',header='ns,mV',comments='',fmt='%.6f')
    return [j,l,z,t,q,i,b,v,step,p,bat,esr,*a,up,*bad]
if __name__=='__main__':
    label=sys.argv[1]
    block=(dst/(label+'.inc')).read_text() if '--saved' in sys.argv else extract_grid(label)
    if '--extract' in sys.argv:sys.exit(0)
    jobs=[(j,5,3,15) for j in ([9,45,52,64,82,90,95,102,*[i for i,c in enumerate(cases[:103]) if c[1]==3 and i not in (45,52,95)]] if label=='0.25' else range(103))]
    if label in ('0.2','relief'):
        jobs.extend((j,p,3,15) for j in (0,9,45,52) for p in (0,2,10))
        jobs.extend((9,5,bat,r) for bat,r in [(3.2,10),(2.8,25),(2.6,40),(2.4,60),(2.,90)])
    batch('../Y3/grid'+label+'.csv',run,jobs,'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+fields+' v25 v100 tail absolute late drives fail025 fail050 fail100')
