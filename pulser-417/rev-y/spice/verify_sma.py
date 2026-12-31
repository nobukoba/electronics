"""Independent AC simulation of the serialized network, 50 ohm normalization."""
import os,tempfile,subprocess
from fit_sma import *
def check(h):
    f,s=read(h)
    ladder=(here/f'sma{h}.inc').read_text().replace(' vp ',' 0 ')
    with tempfile.TemporaryDirectory() as folder:
        p=Path(folder)
        result=np.empty_like(s[1:])
        for j,port in enumerate(('out','jack')):
            circuit='* verify\n'+ladder+f'R1 out 0 50\nR2 jack 0 50\nItest 0 {port} AC 0.04\n'+"""
.control
set numdgt=14
ac lin 300 10Meg 3G
wrdata ac.dat v(out) v(jack)
quit
.endc
.end
"""
            (p/'ac.cir').write_text(circuit)
            subprocess.run([os.environ.get('NGSPICE','ngspice'),'-b','-o','ac.log','ac.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
            a=np.loadtxt(p/'ac.dat')
            assert np.allclose(a[:,0],f[1:])
            result[:,:,j]=a[:,[1,4]]+1j*a[:,[2,5]]
            result[:,j,j]-=1
    err=abs(result-s[1:])
    assert np.allclose(err,np.loadtxt(here/f'fit{h}.csv',delimiter=',',skiprows=2)[:,1:].reshape(err.shape),atol=2e-6)
    print('ngspice AC vs FDTD, max through 1GHz,3GHz',err[:100].max(),err.max())
    np.savetxt(here/f'ac{h}.csv',np.c_[f[1:],result.reshape(-1,4).view(float)],delimiter=',',header='Hz,Re11,Im11,Re12,Im12,Re21,Im21,Re22,Im22',comments='',fmt='%.10g')
if __name__=='__main__':
    for h in map(float,sys.argv[1:]):check(h)
