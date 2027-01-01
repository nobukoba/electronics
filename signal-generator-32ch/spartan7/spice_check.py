"""Independent check of two all-enabled nominal traces using ngspice shared library."""
import os,ctypes as c
from pathlib import Path
import numpy as np
from analyze import crossings
root=Path(os.environ.get('NGDIR','C:/Program Files/KiCad/10.0/bin'))
folder=os.add_dll_directory(str(root))
lib=c.CDLL(str(root/'ngspice.dll'))
log=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def output(s,*args):
    log.append(s.decode(errors='replace'))
    return 0
lib.ngSpice_Init(output,None,None,None,None,None,None)
deck=['SG32 differential equivalent - two 32-channel groups','.options reltol=1e-5']
for g in (1,2):
    x,y=np.loadtxt(f'work/src-{g}.txt').T
    i=(x>18)&(x<47)
    # Load identical current shape into 32 sources, shifted by package delay
    for k in range(32):
        label=f'{g}_{k}'
        a='a'+label
        b='b'+label
        if k==0:
            pts='\n+ '.join(f'{u}n {v}m' for u,v in zip(x[i],y[i]))
            deck.append(f'Vdrive{g} d{g} 0 PWL(0 {y[0]}m\n+ {pts})')
            deck.append(f'G{label} 0 {a} d{g} 0 1')
        else:
            # Unity-gain matched delay line, low-impedance source
            deck.extend([f'Td{label} d{g} 0 e{label} 0 Z0=50 TD={65*k/31}p',
                         f'Rd{label} e{label} 0 50',f'G{label} 0 {a} e{label} 0 1'])
        deck.extend([f'Rs{label} {a} 0 500',f'Cs{label} {a} 0 1p',
                    f'Tx{label} {a} 0 {b} 0 Z0=100 TD=1.5n',
                    f'Rl{label} {b} 0 100',f'Cl{label} {b} 0 2p'])
        if k:deck.append(f'Cm{label} {b} b{g}_{k-1} 0.05p')
deck+=['.tran 5p 50n 0 5p','.end']
Path('work/check.cir').write_text('\n'.join(deck)+'\n')
path=Path('work/spice.dat')
path.unlink(missing_ok=True)
for cmd in ['source work/check.cir','run','set wr_singlescale','wrdata work/spice.dat '+' '.join(f'v(b{g}_{j})' for g in [1,2] for j in range(32))]:
    lib.ngSpice_Command(cmd.encode())
Path('work/spice.log').write_text('\n'.join(log))
data=np.loadtxt(path).T
t=data[0]*1e9
assert t[-1]>=49.99
report=['gap_ns,ch,low100_ns,low0_ns,max_voltage_difference_mV']
for g in (1,2):
    ref=np.loadtxt(f'trace-{g}ns.csv',delimiter=',',skiprows=1).T
    for k in range(32):
        v=data[1+32*(g-1)+k]*1000
        a,b=[crossings(t,v,l) for l in [-100,0]]
        assert len(a)==len(b)==4
        diff=max(abs(np.interp(ref[0],t,v)-ref[k+1]))
        report.append(f'{g},{k},{a[2]-a[1]:.6f},{b[2]-b[1]:.6f},{diff:.6f}')
Path('spice.csv').write_text('\n'.join(report)+'\n')
print(report[1],report[-1])
