"""Local 3D propagation coupon approximating the uniform part of the common J1 pad."""
from pathlib import Path
import numpy as np
import csv,ctypes as ct,sys
here=Path(__file__).resolve().parent
pulse=ct.CDLL(str(Path(sys.argv[1]).resolve())).pulse
ptr=ct.c_void_p
pulse.argtypes=[ptr]+[ct.c_int]*10+[ct.c_float,ptr,ptr]
pulse.restype=None
def test(h,er,width,gap):
    nx,ny,nz=[round(l/h)+1 for l in (16,8,6)]
    ny=ny|1
    top=round(3.6/h)
    bot=top-round(1.53/h)
    s=round(width*.5/h);g=s+round(gap/h)
    x1,x2=round(3.5/h),round(7/h)
    dt=.55*h/.299792458
    t=np.arange(0,86,dt)
    src=np.exp(-.5*((t-29)/6.5)**2).astype('f')
    data=np.zeros((len(t),4),'d')
    work=np.zeros((9,nx,ny,nz),'f')
    pulse(work.ctypes.data,nx,ny,nz,len(t),top,bot,s,g,x1,x2,er,src.ctypes.data,data.ctypes.data)
    def probe(j,x):
        v=data[:,j]
        i=data[:,j+1]
        peak=t[np.argmax(v)]
        win=abs(t-peak)<16
        return float((t[win]*v[win]).sum()/v[win].sum()),float(v[win].sum()/i[win].sum())
    a,z1=probe(0,x1);b,z2=probe(2,x2)
    delay=(b-a)/(h*(x2-x1))
    print(h,er,z1,z2,delay,flush=True)
    assert np.isfinite(data).all()
    return [h,er,2*h*s,h*(g-s),h*(top-bot),z1,z2,delay],np.c_[t,data]
if __name__=='__main__':
    from field import section
    from field import here as em
    pads=section('gtl','shared-SMA')
    edge=max(b for n,a,b in pads if n=='OUT')
    gap=min(a for n,a,b in pads if n=='SHIELD' and a>0)-edge
    assert abs(edge-.65)<.001 and abs(gap-.3125)<.002
    with (here/'yee.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('h_mm er w_mm gap_mm core_mm Z1_ohm Z2_ohm ps_mm'.split())
        for h,er,spacing in [(.125,1.,.25),(.125,4.3,.25),(.0625,4.3,.25),(.125,4.3,.375),(.0625,4.3,.375),(.0625,4.3,gap),(.0520833333333,4.3,gap)]:
            row,tr=test(h,er,2*edge,spacing)
            w.writerow(np.round(row,6));f.flush()
            np.savetxt(here/'yee-wave.csv',tr,delimiter=',',header='ps,V1,I1,V2,I2',comments='',fmt='%.7g')
