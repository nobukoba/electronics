"""J1 local three-dimensional electrostatics. Dimensions in mm."""
from matrix import charges, copper, base, np, csv, ProcessPoolExecutor
from zipfile import ZipFile
import re

# Nominal, one factor at a time and correlated extremes. Not a distribution.
nom = dict(width=1., board=1.60, dk=4.3, cu=.035, mask=.0127,
           drill=0., shift=0., solder=.15)
ends = dict(width=(.8,1.2),board=(1.44,1.76),dk=(4.,4.6),cu=(.030,.040),
            mask=(.008,.025),drill=(-.08,.13),shift=(-.075,.075),solder=(.05,.25))


def cases():
    yield 'nom',nom
    for key,values in ends.items():
        for i,v in enumerate(values):
            yield key+str(i),dict(nom,**{key:v})
    for i in range(2):
        # Extra local loading only. FDTD already includes width, dk and board.
        ext = {k:ends[k][i] for k in ('cu','mask','drill','shift','solder')}
        yield 'local'+str(i),dict(nom,**ext)
        yield 'all'+str(i),dict(nom,**ext,width=ends['width'][i],
                                board=ends['board'][1-i],dk=ends['dk'][i])


def solve(job):
    name,h,s = job
    n = 2*round(5/h)+1
    center = (4.5,12.0)
    def read(ext):
        return copper(ext,h,n,{'OUT':2},center,s['width'] if ext in ('gbl','gtl') else 1.)
    y,x = np.mgrid[:n,:n]*h - (n//2)*h
    x += center[0]
    y += center[1]
    cu,mask = s['cu'],s['mask']
    core = s['board']-2*cu
    air = cu+np.array([0,mask,.05,.15,.25,.48,.96,1.8,3.4])
    z = np.r_[-air[::-1],core*np.array([0,.05,.12,.24,.38,.50,.62,.76,.88,.95,1]),core+air]
    e = np.ones((len(z)-1,n,n))
    e[9:19,:,x[0]>=0] = s['dk']
    metal = np.zeros((len(z),n,n),np.uint8)
    for i,step,layer,opening in [(9,-1,read('gbl'),read('gbs')),(19,1,read('gtl'),read('gts'))]:
        metal[i] = metal[i+step] = layer
        a = min(i,i+step)
        e[a][(opening==0)&(layer==0)&(x>=0)] = 1+2.8*mask/cu
        e[a+step][(opening==0)&(layer>0)] = 3.8
    with ZipFile(base.parent/'gerber/PP417-Y-single-DRAFT.zip') as f:
        drill = f.read(next(k for k in f.namelist() if k.endswith('-PTH.drl'))).decode()
    holes = 0
    for line in drill.splitlines():
        if line in ('T1','T2'):
            dia = .30 if line=='T1' else .85
        if not line.startswith('X'):
            continue
        u,v = map(float,re.findall(r'[.0-9]+',line))
        if max(abs(u-center[0]),abs(v-center[1]))>4.7:
            continue
        code = metal[9,round((v-center[1])/h)+n//2,round((u-center[0])/h)+n//2]
        ring = (x-u-s['shift'])**2+(y-v)**2 <= ((dia+s['drill'])/2)**2
        assert code and ring.any()
        metal[9:20,ring] = code
        holes += 1
    assert holes==6,holes
    # Rectangular pin envelope and a stepped surrogate for the solder wetting.
    pin = (x>=0)&(x<=2.8)&(abs(y-13.1)<=.48)
    metal[20:27,pin] = 2
    fillet = (x>=0)&(x<=3.0)&(abs(y-13.1)<=.48+s['solder'])
    for j in range(20,25):
        if z[j]-core-cu <= s['solder']+1e-7:
            metal[j,fillet] = 2
    for start in (2,20):
        metal[start:start+7,(x>=0)&(x<=4)&(abs(abs(y-13.1)-2.54)<.45)] = 1
    val = charges(metal,e,h,np.diff(z),[2])[0][0]
    assert 0 < val < 10
    print(name,h,val,flush=True)
    return [name,h,*s.values(),round(val,8)]


if __name__=='__main__':
    jobs = [(name,h,s) for h in (.08,.05) for name,s in cases()
            if h==.05 or name in ('nom','local0','local1','all0','all1')]
    with ProcessPoolExecutor(3) as pool,(base/'fab-local.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case','h_mm',*nom,'C_pF'])
        for row in pool.map(solve,jobs):
            w.writerow(row)
            f.flush()
