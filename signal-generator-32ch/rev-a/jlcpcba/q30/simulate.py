"""PCB -> odd-mode cascades for both legs -> coupled adjacent receiver loads."""
from pathlib import Path
import os,sys,json,csv
import numpy as np
from scipy.spatial import cKDTree
from scipy.fft import rfft,irfft,rfftfreq
from scipy.special import ndtr
import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'spice'))
from field import section
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('../../../spartan7').resolve()))
from analyze import crossings,logic,plt
geom=json.loads(Path('geometry.json').read_text())
def write(path,header,rows):
    with open(path,'w',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def sample(name):
    parts=[]
    for layer,a,b,w,l in geom[name]:
        if layer=='via':continue
        m=int(np.ceil(l/.05))
        points=np.array(a)+(np.arange(m)[:,None]+.5)/m*(np.array(b)-a)
        parts.extend((p,layer,round(1000*w),l/m) for p in points)
    return parts
def lines(name):
    mate=sample(name[:-1]+('N' if name[-1]=='P' else 'P'))
    tree=cKDTree([r[0] for r in mate if r[1]!='F.Cu'])
    ss=sample(name);gaps=tree.query([r[0] for r in ss])[0]
    rows=[]
    for (xy,la,w,dl),d in zip(ss,gaps):
        inner=la=='In3.Cu'
        # Gap bins: tightly coupled escape, main trunk, separated breakouts.
        pitch=1200 if la=='F.Cu' or d>.65 else 480 if d>.4 else 320 if d>.26 else 210
        gap=max(100,pitch-w)
        z,td=section(inner,w,gap)
        group=0 if la=='F.Cu' else 1 if 36.5<xy[0]<53.5 and xy[1]<44 else 2 if xy[1]<47.5 else 3
        key=(group,la,w,gap)
        if rows and rows[-1][0]==key:rows[-1][1]+=dl
        else:rows.append([key,dl,z,td])
    return rows
names=[f'CH{i:02}_{p}' for i in range(32) for p in 'PN']
allparts=[lines(n) for n in names]
write('sections.csv','net order group layer width_um gap_bin_um length_mm odd_pair_ohm ps_per_mm',
      [[n,i,*key,round(dl,6),round(z,3),round(td,4)] for n,parts in zip(names,allparts) for i,(key,dl,z,td) in enumerate(parts)])
# Four regions for delay reporting. Transient solver retains individual gap bins.
def region(parts,g):
    time=sum(dl*td for key,dl,z,td in parts if key[0]==g)
    return time,sum(dl*td*z for key,dl,z,td in parts if key[0]==g)/time
zones=np.array([[region(parts,g) for parts in allparts] for g in range(4)])

inner=np.array([parts[-1][0][1]=='In3.Cu' for parts in allparts])
factor=float(os.environ.get("VIA_SCALE","1"))
via_delay=np.where(inner,5.3,10.1)
delay=zones[:,:,0].sum(axis=0)+via_delay
write('flight.csv','net board_ps',zip(names,delay.round(4)))
print('td ps',delay.min(),delay.max(),'intrapair',max(abs(delay[::2]-delay[1::2])))
if "--sections" in sys.argv:sys.exit(0)
# mV, 20-80 ns, output R, cable Z, load R, load pF, adjacent pF, gap shrink ns, PCB Z factor, KEL pF
cases={'base':(350,.30,500,100,100,2,.05,0,1,.75),
       'lowZ':(350,.30,500,100,100,2,.05,0,.90,.75),
       'highZ':(350,.30,500,100,100,2,.05,0,1.10,.75),
       'short_eye':(247,.45,500,100,100,3,.1,.15,1,1),
       'heavy':(247,.6,1000,110,95,5,.25,.2,1.10,1.5)}
frames=logic()[:,4,:]
def run(case,dt,td_cable=1.5,loss=False):
    amp,rt,rs,zc,rl,cl,cc,shrink,scale,ck=cases[case]
    t=np.arange(round(128/dt))*dt
    # Bandwidth 12 GHz, far above spectral content of smoothed test edges.
    freq=rfftfreq(len(t),dt);idx=freq<=12
    s=2j*np.pi*freq[idx][None,:]
    A=1/rs+s*.001;B=1
    def tl(z,delay,atten=0):
        nonlocal A,B
        arg=s*delay
        if loss and np.any(atten):
            arg=arg+(1+1j)*np.sqrt(freq[idx])[None,:]*atten/8.68588964
        ch=np.cosh(arg);sh=np.sinh(arg)
        A,B=A*ch+B*sh/z,A*z*sh+B*ch
    def cap(pf):
        nonlocal A
        A=A+B*s*pf*.001
    def ind(nh):
        nonlocal B
        B=B+A*s*nh
    for g,zone in enumerate(zones):
        if g==1:
            cap(.20*factor);tl(82,via_delay[:,None]*.001);cap(np.where(inner,.32,.15)[:,None]*factor)
        # Cascade each extracted impedance interval in electrical order.
        groups=[[r for r in path if r[0][0]==g] for path in allparts]
        for j in range(max(map(len,groups))):
            block=np.array([[rows[j][2],rows[j][1]*rows[j][3]*.001,rows[j][1]*.004] if j<len(rows) else [100.,0.,0.] for rows in groups])
            tl(block[:,0,None]*scale,block[:,1,None],block[:,2,None])
    cap(ck/2);ind(1.6);cap(ck/2);tl(zc,td_cable,td_cable/1.5*.8)
    # A*V+B*I=Is. Merge opposite legs as differential equivalents, then solve tridiagonal KCL.
    y=((A/B)[::2]+(A/B)[1::2])/2
    gain=((1/B)[::2]+(1/B)[1::2])/2
    edge=s[0]*cc*.001
    main=y+1/rl+s*cl*.001+edge*np.array([1]+[2]*30+[1])[:,None]
    for g,frame in enumerate(frames):
        srcs=[]
        for ch in range(32):
            edges=np.flatnonzero(np.diff((frame>>ch)&1))+1
            assert len(edges)==4 and edges[2]-edges[1]==g+1
            shape=-np.ones_like(t)
            for i,x in enumerate(edges):
                shape+=2*(-1)**i*ndtr((t-x-.065*ch/31+shrink*(i==2))*1.683242/rt)
            srcs.append(shape*amp*(.01+1/rs))
        for mask in ['all','even'] if case=='base' else ['all']:
            source=np.array(srcs)
            if mask=='even':source[1::2]=source[1::2,:1]
            rhs=gain*rfft(source)[:,idx];diag=main.copy()
            for j in range(1,32):
                r=edge/diag[j-1];diag[j]-=r*edge;rhs[j]+=r*rhs[j-1]
            rhs[-1]/=diag[-1]
            for j in range(30,-1,-1):rhs[j]=(rhs[j]+rhs[j+1]*edge)/diag[j]
            v=irfft(rhs,n=len(t))
            assert np.max(abs(v[:,0]-v[:,int(4/dt)]))<2
            yield g+1,mask,t,v
def metrics(t,y):
    n,z,p=[crossings(t,y,v) for v in (-100,0,100)]
    good=all(len(c)==4 for c in (n,z,p))
    low=lambda a:a[2]-a[1] if len(a)==4 else np.nan
    return [int(good),len(n),len(z),len(p),low(n),low(z),y.min(),y.max(),z[0] if len(z) else np.nan]
rows=[];sums=[];traces={}
for case in cases:
    for gap,mask,t,v in run(case,.005):
        a=np.array([metrics(t,y) for y in v])
        rows.extend([case,gap,mask,i,*vals] for i,vals in enumerate(a))
        if mask=='even':
            print('odd OFF peak',v[1::2].max());continue
        traces[case,gap]=v
        ok=a[:,0]>0
        bounds=lambda k: [round(f(a[ok,k]),5) for f in (np.min,np.max)] if any(ok) else ['','']
        sums.append([case,gap,int(sum(ok)),*bounds(4),*bounds(5),round(np.ptp(a[:,8])*1e3,2)])
        print(sums[-1])
write('results.csv','case gap_ns mask ch pass neg_edges zero_edges pos_edges low100_ns low0_ns min_mV max_mV first_rise_ns',rows)
write('summary.csv','case gap_ns pass_count low100_min_ns low100_max_ns low0_min_ns low0_max_ns rise_skew_ps',sums)
for g,m,x,y in run('base',.01):
    if m=='all':
        err=np.max(abs(y-traces['base',g][:,::2]))
        print('sample check mV',err);assert err<.01
fig,axs=plt.subplots(3,2,figsize=(11,8),layout='constrained',sharex=True,sharey=True)
for i,case in enumerate(['base','short_eye','heavy']):
    for j,gap in enumerate([1,2]):
        ax=axs[i,j];v=traces[case,gap];passed=sum(metrics(t,y)[0] for y in v)
        ax.axhspan(-100,100,color='#f3ebd8')
        ax.plot(t-26,v.T,color='#007d78' if passed==32 else '#bd4835',lw=.9,alpha=.35)
        ax.set_title(f'{case}     /     {gap} ns setting     /     {passed} of 32 pass',loc='left',fontsize=11)
        ax.grid(alpha=.18);ax.set_xlim(.5,5.6);ax.set_ylim(-510,510)
        if j==0:ax.set_ylabel('Differential (mV)')
        if i==2:ax.set_xlabel('Time from first falling bit (ns)')
        sel=(t>=26)&(t<=32)
        np.savetxt(f'{case}-{gap}ns.csv',np.c_[t[sel]-26,v[:,sel].T],delimiter=',',fmt='%.4f',header='ns,'+','.join('ch'+str(k) for k in range(32)),comments='')
fig.suptitle('SG32   /   Routed PCB + assumed cable and receiver     •     shaded band ±100 mV',fontsize=14)
fig.savefig('routed.png',dpi=155)


sweep=[]
for case in ['base','heavy']:
    for cable in [.5,1.5,3.,5.]:
        for g,mask,t,v in run(case,.005,cable,True):
            if mask!='all':continue
            a=np.array([metrics(t,y) for y in v])
            valid=a[:,0]>0
            sweep.append([case,cable,g,int(sum(valid)),round(min(a[valid,4]),5) if any(valid) else '',round(max(a[valid,4]),5) if any(valid) else ''])
write('loss.csv','case cable_ns gap_ns pass_count low100_min_ns low100_max_ns',sweep)


