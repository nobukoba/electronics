"""32-pair differential behavioral analysis. ns, volts, ohms, pF."""
from pathlib import Path
from functools import lru_cache
import csv
import numpy as np
from scipy.fft import dct,idct,rfft,irfft,rfftfreq
from scipy.signal import lfilter
from scipy.special import ndtr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE=Path(__file__).resolve().parent
CH=np.arange(32)
ALL=(1<<32)-1
MASKS={'all':ALL,'even':0x55555555,'odd':0xaaaaaaaa,'off':0,'except15':ALL^(1<<15),
       **{f'ch{i}':1<<i for i in CH.tolist()}}
# GPIO ramp, B skew, translator threshold, inter-channel converter delay,
# LVDS edge, line Z, end load, effective C, C to adjacent differential nets, drive
PROFILES={'base':(2,0,1.4,0,.30,100,100,2,.05,5),
          'early':(3,-.25,1.2,-.1,.30,110,95,4,.15,4),
          'late':(1,.25,1.6,.1,.30,90,105,2,.05,5),
          'coupling':(2,0,1.4,0,.20,100,100,3,.30,5)}
def shift(old,mask):
    # Four 595s. Keep latched outputs unchanged until the common latch.
    reg=old
    for i in range(31,-1,-1):
        reg=((reg<<1)|(mask>>i&1))&ALL
    return reg

def filt(x,edge,dt):
    # first order 20-80 response, settled initial condition
    a=np.exp(-dt*np.log(4)/edge)
    return x[...,0:1]+lfilter([1-a],[1,-a],x-x[...,0:1],axis=-1)

def times(t,v,level):
    k=np.flatnonzero(np.diff(v>level))
    return t[k]+(level-v[k])*(t[k+1]-t[k])/(v[k+1]-v[k])

def widths(t,v):
    neg=times(t,v,-.1)
    pos=times(t,v,.1)
    if len(neg)==len(pos)==4:
        return neg[2]-neg[1],pos[0]
    return 0.,np.nan

def front(t,g,p,dt):
    r,sk,vth,conv,edge=PROFILES[p][:5]
    def pulse(start):
        return 3.3*np.clip(.5+np.minimum(t-start,start+10-t)/r,0,1)
    # Converter propagation and threshold crossing, differential PECL levels normalized.
    a=filt((pulse(6+.42)>vth).astype(float),.12,dt)
    b=filt((pulse(16+g+sk+.42+conv)>vth).astype(float),.12,dt)
    logic=1-(1-(a>.5).astype(float))*(1-(b>.5).astype(float))
    gate=filt(np.interp(t-.22,t,logic),.13,dt)
    # 4 independent branches. Per-stage pulse skew and part delays are assumed samples.
    edges=times(t,gate,.5)
    def regenerate(e,delay,pwd,rt):
        sign=(-1.)**np.arange(len(e))
        v=np.zeros_like(t)
        for x,s in zip(e,sign):
            v+=s*ndtr((t-x-delay+s*pwd/2)*1.683242/rt)
        return v
    branches=[]
    stage1=[]
    for j in range(4):
        v=regenerate(edges,.44+(j-1.5)*.006,(j-1.5)*.012,.30)
        stage1.append(v)
        k=times(t,v,.5)
        for i in range(8):
            branches.append(regenerate(k,.44+(j-1.5)*.06+(i-3.5)*.0025,(i-3.5)*.005,edge))
    return gate,np.array(stage1),np.array(branches)

@lru_cache(maxsize=8)
def network(n,dt,z,rl,cl,cc,rb,delay):
    # Exact frequency-domain solution for lossless lines, shunt load capacitance
    # and nearest-neighbor capacitors at far end. Open-edge Laplacian diagonalized by DCT.
    s=2j*np.pi*rfftfreq(n,dt)
    cm=cl+cc*(2-2*np.cos(np.pi*CH/32))
    yl=1/rl+s[None,:]*cm[:,None]*.001
    ys=1/(2*rb)+s*.001 # 1 pF source differential parasitic
    c=np.cosh(s*delay)
    sh=np.sinh(s*delay)
    return 1/(ys*(c+z*sh*yl)+sh/z+c*yl)

def bus(data,p,dt,rb=820,delay=1.5):
    z,rl,cl,cc=PROFILES[p][5:9]
    h=network(data.shape[-1],dt,z,rl,cl,cc,rb,delay)
    return idct(irfft(rfft(dct(data,axis=0,norm="ortho"))*h),axis=0,norm="ortho")

@lru_cache(maxsize=2)
def cached(g,p,dt):
    return front(np.arange(round(128/dt))*dt,g,p,dt)

def run(g,p,mask,dt=.01,rb=820,fpga=False):
    t=np.arange(round(128/dt))*dt
    on=((mask>>CH)&1).astype(bool)
    gate,stage1,b=cached(g,p,dt)
    if fpga:
        # Illustrative LVDS pin, not an AMD timing model.
        b=sum(s*ndtr((t[None,:]-edge-CH[:,None]*.005)*1.683242/.30)
              for edge,s in [(6,1),(16,-1),(16+g,1),(26+g,-1)])
        current=.0035*(2*b*on[:,None]-1)
        rb=1e9
    else:
        current=(2*b-1)*on[:,None]*PROFILES[p][-1]*.001-2.5/(2*rb)
    v=bus(current,p,dt,rb)
    # ensure no wrap-around contamination near the next pulse
    assert np.max(np.abs(v[:,0]-v[:,int(4/dt)]))<.001
    return t,v,on,gate,stage1,b

def stats(t,v,on):
    q=np.array([widths(t,y) for y in v[on]]).reshape(-1,2)
    a=[len(q),np.sum(q[:,0]>0)]
    if len(q):
        a+=[q[:,0].min(),q[:,0].max(),np.ptp(q[:,1])*1000,
            v[on].max()*1000,v[on].min()*1000]
    else: a+=[np.nan]*5
    if (~on).any():
        a+=[v[~on].max()*1000,np.sum(v[~on].max(axis=1)>=-.1),np.sum(v[~on].max(axis=1)>=.1)]
    else:a+=[np.nan,0,0]
    return np.round(a,5).tolist()

def main():
    rows=[]
    for p in PROFILES:
        for g in [1,1.5,2,2.5,3]:
            for name,m in MASKS.items():
                if name.startswith('ch') and (name!='ch0' and (p!='base' or g!=1)):continue
                t,v,on,*_=run(g,p,m)
                rows.append(['MCU',p,g,name,f'{m:08X}',*stats(t,v,on)])
    for g in (1,2,3):
        for name in ['all','even','off']:
            t,v,on,*_=run(g,'base',MASKS[name],fpga=True)
            rows.append(['FPGA-proxy','base',g,name,f'{MASKS[name]:08X}',*stats(t,v,on)])
    with open(BASE/'summary.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('design scenario set_ns pattern mask on clean_pairs low_min_ns low_max_ns first_edge_spread_ps on_peak_mV on_min_mV off_peak_mV off_above_minus100 off_above_plus100'.split())
        w.writerows(rows)
    print('runs',len(rows))
    for r in rows:
        if r[2] in (1,2) and r[3]=='even':print(r)
    check()
    plots()

def check():
    checks=[]
    with open(BASE/'sensitivity.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['scenario','gap_ns','R_ohm','OR_edges','valid_pairs','max_off_mV','max_off_mV_5ps','max_width_diff_ps','dropped_or_gained'])
        for p in PROFILES:
            for g in (1,2):
                for rb in (680,820,1000):
                    results=[]
                    for dt in (.01,.005):
                        t,v,on,gate,*_=run(g,p,MASKS['even'],dt,rb)
                        q=np.array([widths(t,y)[0] for y in v[on]])
                        results.append((q,v[~on].max()*1000))
                    (a,b),(c,d)=results
                    w.writerow([p,g,rb,len(times(t,gate,.5)),sum(a>0),round(b,2),round(d,2),
                                round(max(abs(a-c))*1000,2),sum((a>0)!=(c>0))])
    # all OE outputs are initially held low; 32 bits transferred MSB first, one common latch.
    old=0
    with open(BASE/'switching.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['pattern','old','latched','max_while_held_low_mV','unsafe_mid_high_rises','guard_us'])
        for name in ['all','even','odd','off']+[f'ch{i}' for i in range(32)]+['off']:
            m=shift(old,MASKS[name])
            assert m==MASKS[name]
            t=np.arange(12800)*.01
            state=((old>>CH)&1)[:,None]
            nxt=((m>>CH)&1)[:,None]
            # Two opposite OE transitions in one periodic window. Edge speed is hypothetical.
            window=ndtr((t-32-CH[:,None]*.02)/.3)-ndtr((t-96-CH[:,None]*.02)/.3)
            oe=state+(nxt-state)*window
            hold=bus(-.005*oe-2.5/1640,'base',.01)
            high=bus(.005*oe-2.5/1640,'base',.01)
            hits=np.sum((high[:,2000]<-.1)&(high[:,5000]>.1))
            assert hits==(m & ~old).bit_count()
            w.writerow([name,f'{old:08X}',f'{m:08X}',round(hold[:,:8000].max()*1000,2),hits,5])
            old=m
    for g in (1,2):
        t,v,on,*_=run(g,'base',ALL)
        np.savetxt(BASE/f'channels-{g}ns.csv',np.c_[t,v.T][500:4000],fmt='%.6f',delimiter=',',
                   header='ns,'+','.join(f'ch{i}_V' for i in CH),comments='')
        assert stats(t,v,on)[1]==32
    t,v,on,*_=run(1,'base',0)
    assert np.max(abs(v+2.5*100/1740))<1e-9

def plots():
    fig,ax=plt.subplots(3,2,figsize=(10,6.6),layout='constrained')
    for j,g in enumerate((1,2)):
        t,v,on,gate,dist,raw=run(g,'base',ALL)
        a,b,c=ax[:,j]
        a.set_title(f'Set gap   {g} ns',loc='left',weight='bold')
        a.plot(t,gate,label='OR',color='#286d98')
        a.plot(t,dist[0],label='1:4',color='#c46c16')
        a.plot(t,raw[0],label='1:8',color='#048679')
        a.legend(ncol=3,fontsize=8,loc='lower left')
        a.set_xlim(15.5,21)
        b.plot(t,1000*v.T,alpha=.45,lw=1,color='#007768')
        b.axhspan(-100,100,color='#f4e4c8')
        b.set_xlim(17.5,23)
        b.set_ylim(-750,600)
        for p,col in [('base','#286d98'),('coupling','#ba5232')]:
            t,v,on,*_=run(g,p,MASKS['even'])
            c.plot(t,1000*v[~on].max(axis=0),label=p,color=col)
        c.axhline(-100,color='black',ls='--',lw=.8)
        c.legend(fontsize=8,ncol=2,loc='lower right')
        c.set_xlim(7,34)
        c.set_ylim(-205,-82)
        c.set_xlabel('Time (ns)')
        for z in (a,b,c): z.grid(alpha=.18)
    for z,name in zip(ax[:,0],['Logic (normalized)','32 ON pairs (mV)','OFF maximum (mV)']):
        z.set_ylabel(name)
    fig.suptitle('STM32G474 + differential OR + LVDS fan-out   /   behavioral model',fontsize=13)
    fig.savefig(BASE/'waveforms.png',dpi=150)

if __name__=='__main__':main()

