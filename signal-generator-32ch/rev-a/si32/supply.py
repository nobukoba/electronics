"""Sensitivity of a simplified FPGA supply network to correlated increments.
No regulator loop or package model. Run with same KiCad DLL as circuit.py.
"""
import os,ctypes as c,numpy as np,csv
from pathlib import Path
here=Path(__file__).resolve().parent
extra=int(os.environ.get('SG32_EXTRA','0'))
if extra:
    here=here.parent/'study'
work=here/'work'/('supply'+str(extra) if extra else 'supply')
work.mkdir(parents=True,exist_ok=True)
os.chdir(work)
folder=Path(os.environ.get('NGDIR','C:/Program Files/KiCad/10.0/bin'))
dll=os.add_dll_directory(str(folder));lib=c.CDLL(str(folder/'ngspice.dll'))
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def output(s,*args):return 0
lib.ngSpice_Init(output,None,None,None,None,None,None)
d=['SG32 rail sensitivity, not a converter model']
rows=[]
for rail,nom,load,r,margin,counts in [('1V0',1,43,41.0666,19.511,[1,1,3,5]),('1V8',1.8,69,48.0784,27.395,[0,1,1,3]),('2V5',2.496,460,33.3511,18.945,[0,1,6,12])]:
    if rail!="2V5":counts[3]+=extra
    for gap in (1,2):
        for factor in (1,2):
            i=len(rows)
            a=f'a{i}';b=f'b{i}';p=f'p{i}'
            d.extend([f'V{i} {a} 0 {nom}',f'R{i} {a} {b} {r}m',f'L{i} {b} {p} {4*factor}n',f'I{i} {p} 0 {load}m'])
            # 1 mA per output on this rail for each 10 ns high. Independent hypothetical rail tests.
            for k,t in enumerate([5,15+gap]):
                d.append(f'Ix{i}_{k} {p} 0 PULSE(0 32m {t}n .3n .3n 9.7n 128n)')
            for j,(cnt,cap,esl) in enumerate(zip(counts,[100,47,4.7,.47],[1,1,.5,.5])):
                if not cnt:continue
                q=f'{i}_{j}'
                d.extend([f'Lc{q} {p} x{q} {(esl+.5)*factor/cnt}n',f'Rc{q} x{q} y{q} {10/cnt}m',f'Cc{q} y{q} 0 {cap*cnt/factor}u'])
            rows.append([rail,gap,factor,p,margin])
d+=['.tran 5p 64n 0 5p','.end']
Path('rail.cir').write_text('\n'.join(d)+'\n')
Path('rail.dat').unlink(missing_ok=True)
for cmd in ['source rail.cir','run','set wr_singlescale','wrdata rail.dat '+' '.join('v('+r[3]+')' for r in rows)]:
    lib.ngSpice_Command(cmd.encode())
x=np.loadtxt('rail.dat').T
assert x.shape[0]==len(rows)+1 and x[0,-1]>63.99e-9
with (here/(f'supply{extra}.csv' if extra else 'supply.csv')).open('w',newline='') as f:
    w=csv.writer(f);w.writerow('rail gap_ns stress_factor drop_mV overshoot_mV prior_DC_margin_mV'.split())
    for row,v in zip(rows,x[1:]):
        w.writerow(row[:3]+[round((v[0]-min(v))*1e3,4),round((max(v)-v[0])*1e3,4),row[4]])
