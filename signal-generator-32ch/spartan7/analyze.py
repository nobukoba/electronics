"""Read actual 1 ns logic samples, validate framing and propagate 32 differential modes."""
from pathlib import Path
from functools import lru_cache
import numpy as np, csv
from scipy.special import ndtr
from scipy.fft import dct,idct,rfft,irfft,rfftfreq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
channels=np.arange(32)
# mV at 100 ohms; assumed transition 20-80 ns, source R, Z0, RL, end pF,
# nearest-neighbor differential pF, worst shift of second rising edge in ns.
cases={'base':(350,.30,500,100,100,2,.05,0),
       'short_eye':(247,.45,500,100,100,3,.1,-.15),
       'heavy':(247,.60,1000,110,95,5,.25,-.20),
       'strong':(600,.20,500,90,105,2,.15,0),
       'source100':(350,.30,100,100,100,2,.05,0)}
def logic():
    rows=list(csv.reader(open(root/'work/pads.csv')))
    assert len(rows)==90*128
    samples=[]
    for k,(time,p,n) in enumerate(rows):
        assert int(time)==164500+k*1000
        assert int(p,16)^int(n,16)==0xffffffff
        samples.append(int(p,16))
    expected=np.zeros(len(rows),np.uint32)
    for i in range(90):
        j=i%45
        mask=([0,0x55555555,0xaaaaaaaa,0x80000001]+[0xffffffff]*8+[0])[j] if j<=12 else 1<<(j-13)
        start=i*128+8+8+((j-4)%8)
        gap=1+i//45
        for x in [start,start+10+gap]:expected[x:x+10]=mask
    assert np.array_equal(samples,expected),np.where(samples!=expected)
    print('PASS differential bit checks',len(samples)*32)
    return np.array(samples,dtype=np.uint32).reshape(2,45,128)
def crossings(t,y,level):
    k=np.flatnonzero(np.diff(y>level))
    return t[k]+(level-y[k])*(t[k+1]-t[k])/(y[k+1]-y[k])
@lru_cache(maxsize=3)
def hmatrix(dt,case):
    _,_,rs,z,rl,cl,cc,_=cases[case]
    s=2j*np.pi*rfftfreq(round(128/dt),dt)
    yl=1/rl+s[None,:]*.001*(cl+cc*(2-2*np.cos(np.pi*channels/32)))[:,None]
    ys=1/rs+s*.001
    ch=np.cosh(s*1.5)
    sh=np.sinh(s*1.5)
    return 1/(ys*(ch+z*sh*yl)+sh/z+ch*yl)
def simulate(frame,case,dt):
    amp,rt,rs,z,rl,cl,cc,shrink=cases[case]
    pattern=((frame.astype(np.int64)[None,:]>>channels[:,None])&1)
    active=pattern.any(axis=1)
    t=np.arange(round(128/dt))*dt
    source=np.full((32,len(t)),-1.)
    for ch in channels[active]:
        edges=np.flatnonzero(np.diff(pattern[ch]))+1
        assert len(edges)==4
        for k,x in enumerate(edges):
            center=x+.065*ch/31+shrink*(k==2)
            ix=slice(*np.searchsorted(t,[center-3,center+3]))
            a=2*(-1)**k
            source[ch,ix]+=a*ndtr((t[ix]-center)*1.683242/rt)
            source[ch,ix.stop:]+=a
    current=source*amp*(.01+1/rs)
    h=hmatrix(dt,case)
    v=idct(irfft(rfft(dct(current,axis=0,norm='ortho'))*h),axis=0,norm='ortho')
    assert np.max(abs(v[:,0]-v[:,int(4/dt)]))<1
    return t,v,active,current
def measure(t,v,on):
    out=[]
    for ch,y in enumerate(v):
        neg,zero,pos=[crossings(t,y,a) for a in [-100,0,100]]
        valid=on[ch] and len(neg)==len(zero)==len(pos)==4
        out.append([ch,int(on[ch]),len(neg),len(zero),len(pos),int(valid),
                    neg[2]-neg[1] if valid else np.nan,zero[2]-zero[1] if valid else np.nan,
                    y.min(),y.max()])
    return np.array(out)
def main():
    bits=logic()
    fig,axes=plt.subplots(2,2,figsize=(10,5.6),layout='constrained')
    with open(root/'channels.csv','w',newline='') as f,open(root/'summary.csv','w',newline='') as g:
        w=csv.writer(f); h=csv.writer(g)
        w.writerow('case gap_ns mask ch on n_minus100 n_zero n_plus100 clean low100_ns low0_ns min_mV max_mV'.split())
        h.writerow('case gap_ns mask enabled clean low100_min_ns low100_max_ns low0_min_ns low0_max_ns worst_off_mV'.split())
        for case in cases:
            for gap in (1,2):
                for j in ([9,1,2,3,0]+(list(range(13,45)) if case=='base' else [])):
                    frame=bits[gap-1,j]
                    label=f'{int(frame.max()):08X}'
                    t,v,on,current=simulate(frame,case,.01)
                    r=measure(t,v,on)
                    valid=r[:,5]>0
                    widths=[op(r[valid,i]) if valid.any() else np.nan for i in (6,7) for op in (min,max)]
                    vals=[case,gap,label,on.sum(),valid.sum(),*np.round(widths,5),round(v[~on].max(),3) if (~on).any() else np.nan]
                    h.writerow(vals)
                    for line in r:w.writerow([case,gap,label,*np.round(line,6)])
                    if j!=9:continue
                    t2,v2,on2,_=simulate(frame,case,.005)
                    b=measure(t2,v2,on2)
                    assert np.array_equal(r[:,2:6],b[:,2:6])
                    print(*vals,'step_diff_ps',round(np.max(abs(r[valid,6]-b[valid,6]))*1000,3) if valid.any() else '-')
                    if case not in ('base','heavy'):continue
                    a=axes[int(case=='heavy'),gap-1]
                    a.axhspan(-100,100,color='#ece8dc')
                    a.plot(t-31,v.T,alpha=.35,color='#087d78' if case=='base' else '#b44918',lw=.9)
                    a.set_xlim(-.5,5.5);a.set_ylim(-520,520);a.grid(alpha=.18)
                    a.set_title(f'{case}    |    set {gap} ns    |    {valid.sum()}/32 clean',loc='left',fontsize=10)
                    a.set_ylabel('Differential (mV)')
                    if case=='heavy':a.set_xlabel('Time from first falling bit (ns)')
                    if case=='base':
                        np.savetxt(root/f'trace-{gap}ns.csv',np.c_[t,v.T][1800:5000],delimiter=',',fmt='%.5f',comments='',header='ns,'+','.join(f'ch{i}_mV' for i in channels))
                        np.savetxt(root/f'work/src-{gap}.txt',np.c_[t,current[0]],fmt='%.8f')
    fig.suptitle('XC7S15   /   RTL to receiver model     •     32 LVDS pairs     •     shaded band ±100 mV')
    fig.savefig(root/'waveforms.png',dpi=160)
if __name__=='__main__':main()
