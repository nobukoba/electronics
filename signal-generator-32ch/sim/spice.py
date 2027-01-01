import os,ctypes as c
from pathlib import Path
def run(deck):
    root=Path(os.environ.get('NGDIR','C:/Program Files/KiCad/10.0/bin'))
    folder=os.add_dll_directory(str(root))
    lib=c.CDLL(str(root/'ngspice.dll'))
    log=[]
    @c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
    def out(s,*args):
        log.append(s.decode(errors='replace'))
        return 0
    lib.ngSpice_Init(out,None,None,None,None,None,None)
    Path('work').mkdir(exist_ok=True)
    Path('work/test.cir').write_text(deck)
    import re, numpy as np
    def fixed(m):
        pairs=re.findall(r"\(([^,]+),([^)]+)\)",m[2])
        a,b=np.array(pairs,float).T
        return m[1]+" VALUE = {"+str(np.interp(2.5,a,b))+"}\n"
    src=Path("SCEM720/SN74AUC1G32.cir").read_text()
    model,n=re.subn(r"(?m)^(E\w+ \w+ VEE) TABLE .*\n((?:^\+\(.*\n)+)",fixed,src)
    assert n==7
    model=re.sub(r"(?im)^\.model sw.*","",model)
    model=re.sub(r"(?im)^S(\w+)\s+(\S+\s+\S+)\s+VCC GND SW2.*",r"Rsw\1 \2 10m",model)
    model=re.sub(r"(?im)^SICC .*","Ricc VCC GND 60meg",model)
    Path("work/model.cir").write_text(model)
    Path('work/data.txt').unlink(missing_ok=True)
    for cmd in ['set ngbehavior=ps','source work/test.cir','run','set wr_singlescale','wrdata work/data.txt v(a) v(b) v(y)']:
        lib.ngSpice_Command(cmd.encode())
    Path('work/log').write_text('\n'.join(log))
    print('\n'.join(log[-12:]))
if __name__=='__main__':
    run("""OR
.include work/model.cir
vdd vcc 0 2.5
va a 0 pulse(0 3.3 5n 1n 1n 9n 50n)
vb b 0 pulse(0 3.3 16n 1n 1n 9n 50n)
x1 y a b vcc 0 SN74AUC1G32
cl y 0 5p
.tran 5p 35n
.end
""")




