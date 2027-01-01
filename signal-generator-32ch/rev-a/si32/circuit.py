"""Generate and run one simultaneous 32-load frequency sweep."""
import ctypes as c, os,csv,math
from pathlib import Path
import numpy as np
from scipy.special import ndtr
import sys
here=Path(__file__).resolve().parent
case,mask=sys.argv[1:3];g=1
assert mask in ('all','even')
work=here/'work'
run=case
if len(sys.argv)>3:
    import json
    params=json.loads(sys.argv[3])
    assert case=='heavy' and mask=='all'
    run=params.pop('label')
    assert run.isalnum()
    work=here.parent/'study/work'
outdir=work/f'{run}-{mask}-ac'
outdir.mkdir(parents=True,exist_ok=True)
os.chdir(outdir)
folder=Path(os.environ.get('NGDIR','C:/Program Files/KiCad/10.0/bin'))
dll=os.add_dll_directory(str(folder));lib=c.CDLL(str(folder/'ngspice.dll'))
log=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def output(s,*args):
    log.append(s.decode(errors='replace'));return 0
lib.ngSpice_Init(output,None,None,None,None,None,None)
sections=list(csv.DictReader(open(here.parent/'spice/sections.csv')))
deck=['SG32 routed board 32ch differential-equivalent Norton half branches','.options reltol=1e-5 method=trap']
checks=[]
amp,rt,rs,zc,rl,cl,cc,shrink,scale,ck={
    'base':(350,.30,500,100,100,2,.05,0,1,.75),
    'short_eye':(247,.45,500,100,100,3,.1,.15,1,1),
    'heavy':(247,.6,1000,110,95,5,.25,.2,1.10,1.5)}[case]
if len(sys.argv)>3:
    assert set(params)<=set('amp rt zc rl cl shrink scale ck'.split())
    amp,rt,zc,rl,cl,shrink,scale,ck=[params.get(k,x) for k,x in zip(
        'amp rt zc rl cl shrink scale ck'.split(),[amp,rt,zc,rl,cl,shrink,scale,ck])]
for ch in range(32):
    id=f'{case}{g}_{ch}';out='r'+id
    checks.append((case,g,ch,out))
    enable=int(mask=='all' or ch%2==0)
    if ch:deck.append(f'Cadj{ch} {out} {checks[-2][-1]} {cc}p')
    deck.extend([f'V{id} d{id} 0 DC 0 AC {enable}',f'R{id} {out} 0 {rl}',f'C{id} {out} 0 {cl}p'])
    for pn in 'PN':
        name=f'CH{ch:02}_{pn}';n=id+pn
        sub=[row for row in sections if row['net']==name]
        inner=sub[-1]['layer']=='In3.Cu'
        a='a'+n
        deck.extend([f'G{n} 0 {a} d{id} 0 .5',f'R{n} {a} 0 {2*rs}',f'C{n} {a} 0 .5p'])
        for region in range(4):
            r=[(float(q['length_mm'])*float(q['ps_per_mm']),float(q['odd_pair_ohm'])) for q in sub if int(q['group'])==region]
            td=sum(t for t,z in r);z=sum(t*z for t,z in r)/td
            if region==1:
                deck.extend([f'Cv{n} {a} 0 .1p',f'Tv{n} {a} 0 j{n} 0 Z0=164 TD={5.3 if inner else 10.1}p',f'Cj{n} j{n} 0 {.16 if inner else .075}p'])
                a='j'+n
            b=f'b{region}'+n
            deck.append(f'T{region}{n} {a} 0 {b} 0 Z0={2*z*scale} TD={td}p')
            a=b
        deck.extend([f'Cx{n} {a} 0 {ck/4}p',f'L{n} {a} c{n} 3.2n',f'Cy{n} c{n} 0 {ck/4}p',f'Tw{n} c{n} 0 {out} 0 Z0={2*zc} TD=1.5n'])
deck+=['.ac lin 1537 1 12000000001','.end']
Path('bank.cir').write_text('\n'.join(deck)+'\n')
Path('run.dat').unlink(missing_ok=True)
for cmd in ['source bank.cir','run','set wr_singlescale','wrdata run.dat '+' '.join(f'v({o})' for _,_,_,o in checks)]:
    lib.ngSpice_Command(cmd.encode())
Path('ng.log').write_text('\n'.join(log))
data=np.loadtxt('run.dat').T
assert data.shape==(65,1537), (data.shape,log[-5:])
assert np.allclose(data[0],1+np.arange(1537)*1e9/128)
h=data[1::2]+1j*data[2::2]
assert np.isfinite(h).all()
# Drive 128 ns periodic double pulses. DC on inactive outputs is held low.
t=np.arange(64000)*.002
bias=-amp*(.01+1/rs)/(1/rl+1/rs)
for g in (1,2):
    y=np.zeros_like(t)
    for k,u in enumerate([16,26,26+g-shrink,36+g]):
        y+=2*(-1)**k*ndtr((t-u)*1.683242/rt)
    src=np.fft.rfft(y*amp*(.01+1/rs))[:1537]
    v=bias+np.fft.irfft(h*src,n=len(t))
    ix=(t>=12)&(t<44)
    np.savez_compressed(work/f'{run}-{mask}-{g}.npz',t=t[ix]-12,v=v[:,ix])
print(case,mask,abs(h[:,0]).min(),abs(h[:,0]).max(),flush=True)
