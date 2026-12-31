"""Reference with known exact phase. No TI files needed for this test."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'em'))
import verify_sma,fit_sma
from fit_sma import np,generate
from touchstone import extract

def through():
    f=np.arange(301)*1e7
    t=np.arange(0,1020,.25)
    vs=np.exp(-.5*((t-105)/21)**2)
    trans=np.roll(vs,400)
    s=extract(np.c_[t,vs,.5*vs,.5*trans,.5*trans,.5*vs],f,1020)
    assert np.max(abs(s[:,1,0]-np.exp(-2j*np.pi*f*1e-10)))<1e-10
    assert abs(s[:,0,0]).max()<1e-10
    # Deliberately asymmetric test for Touchstone column order
    asymmetric=extract(np.c_[t,vs,.5*vs,.3*trans,.2*trans,.4*vs],f,1020)
    assert np.allclose(asymmetric[0],[[0,.4],[.6,-.2]])
    with tempfile.TemporaryDirectory() as td:
        p=Path(td);(p/'em').mkdir();(p/'spice').mkdir()
        orig=fit_sma.here
        try:
            fit_sma.here=verify_sma.here=p/'spice'
            for a in (asymmetric,s):
                data=np.c_[f,a.transpose(0,2,1).copy().reshape(-1,4).view(float)]
                np.savetxt(p/'em/smatest.s2p',data,header='# Hz S RI R 50',comments='')
                assert np.allclose(fit_sma.read('test')[1],a)
            generate('test')
            verify_sma.check('test')
            err=np.loadtxt(p/'spice/fittest.csv',delimiter=',',skiprows=1)
            assert err[:101,1:].max()<.002
        finally:fit_sma.here=verify_sma.here=orig
if __name__=='__main__':through()
