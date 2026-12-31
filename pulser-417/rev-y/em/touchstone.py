"""Direct half-step travelling waves at the two Thevenin ports (50 ohms)."""
import sys,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
def extract(raw,f,stop):
    t,vs,*v=raw.T
    taper=np.cos(np.clip((t-stop+150)/150,0,1)*np.pi/2)**2
    ph=np.exp(-2j*np.pi*1e-12*f[:,None]*t)*taper
    # a = Vs/(2 sqrt(R)), b = (V-Vs/2)/sqrt(R)
    return (2*(ph@np.array(v).T)/(ph@vs)[:,None]).reshape(-1,2,2).transpose(0,2,1)-np.eye(2)
def save(h):
    raw=np.loadtxt(here/f'ports{h}.csv',delimiter=',',skiprows=1)
    f=np.arange(301)*1e7
    s=extract(raw,f,1020)
    early=extract(raw,f,760)
    print(h,'DC',s[0].real,'late',abs(raw[raw[:,0]>840,2:]).max())
    for freq in (.5,1,2,3):
        k=f<=freq*1e9
        print(freq,'GHz, max nonreciprocity, singular value, truncation change',abs(s[k,0,1]-s[k,1,0]).max(),np.linalg.svd(s[k],compute_uv=False).max(),abs(early[k]-s[k]).max())
    print('at 1 GHz',s[100])
    assert np.isfinite(s).all()
    arr=s.transpose(0,2,1).copy().reshape(len(s),4)
    np.savetxt(here/f'sma{h}.s2p',np.column_stack((f,arr.view(float))),fmt='%.11g',header='''! Rev Y full board with SLA, approximate PEC SMA, raw FDTD
! 1=C7 OUT to SHIELD, 2=SMA to shell. S11 S21 S12 S22
# Hz S RI R 50''',comments='')
    np.savetxt(here/f'window{h}.csv',np.c_[f,np.max(abs(early-s),axis=(1,2)),abs(s[:,0,1]-s[:,1,0]),np.linalg.svd(s,compute_uv=False)[:,0]],delimiter=',',header='Hz,max_window_delta,reciprocity_error,sigma_max',comments='',fmt='%.8g')
if __name__=='__main__':
    for h in map(float,sys.argv[1:]):save(h)
