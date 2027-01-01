"""Independent transient spot check via KiCad ngspice. Uncoupled receiver, isolated test channels."""
import ctypes as c, os,csv,math
from pathlib import Path
import numpy as np
from scipy.special import ndtr
os.chdir(Path(__file__).resolve().parent)
folder=Path(os.environ.get('NGDIR','C:/Program Files/KiCad/10.0/bin'))
dll=os.add_dll_directory(str(folder));lib=c.CDLL(str(folder/'ngspice.dll'))
log=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def output(s,*args):
    log.append(s.decode(errors='replace'));return 0
lib.ngSpice_Init(output,None,None,None,None,None,None)
sections=list(csv.DictReader(open('sections.csv')))
deck=['SG32 routed board spot-check differential-equivalent Norton half branches','.options reltol=1e-5 method=trap']
checks=[]
for case,amp,rt,rs,zc,rl,cl,shrink,scale,ck in [('base',350,.30,500,100,100,2,0,1,.75),('heavy',247,.6,1000,110,95,5,.2,1.1,1.5)]:
    for g in [1,2]:
        for ch in [0,15,16,31]:
            id=f'{case}{g}_{ch}';out='r'+id
            checks.append((case,g,ch,out))
            # Same 10 ns pulses translated earlier by 12 ns
            x=np.arange(0,32.01,.025);y=-np.ones_like(x)
            for i,u in enumerate([4,14,14+g-shrink,24+g]):
                y+=2*(-1)**i*ndtr((x-u-.065*ch/31)*1.683242/rt)
            y*=amp*(.01+1/rs)
            points='\n+ '.join(f'{a:.3f}n {b:.8f}m' for a,b in zip(x,y))
            deck.extend([f'V{id} d{id} 0 PWL({points})',f'R{id} {out} 0 {rl}',f'C{id} {out} 0 {cl}p'])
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
deck+=['.tran 2p 21n 0 2p','.end']
Path('routed.cir').write_text('\n'.join(deck)+'\n')
Path('run.dat').unlink(missing_ok=True)
for cmd in ['source routed.cir','run','set wr_singlescale','wrdata run.dat '+' '.join(f'v({o})' for _,_,_,o in checks)]:
    lib.ngSpice_Command(cmd.encode())
data=np.loadtxt('run.dat').T;t=data[0]*1e9
assert t[-1]>20.99
rows=[]
for j,(case,g,ch,o) in enumerate(checks):
    ref=np.loadtxt(f'{case}-{g}ns.csv',delimiter=',',skiprows=1).T
    v=np.interp(ref[0]+14,t,data[j+1])*1000
    err=max(abs(v-ref[ch+1]))
    ix=np.flatnonzero(np.diff(v<-100))
    width=ref[0,ix[1]]-ref[0,ix[0]] if len(ix)==2 else 0
    rows.append([case,g,ch,round(err,4),round(width,4)])
with open('check.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('case gap_ns ch max_abs_difference_mV sampled_low100_ns'.split());w.writerows(rows)
print('Peak difference mV',max(x[3] for x in rows));print(rows)
Path('run.dat').unlink()
