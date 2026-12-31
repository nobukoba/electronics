"""Minimal ngspice shared-library interface. Python 3.10+, 64 bit."""
import ctypes as c, os, sys
from pathlib import Path
lib=os.environ.get('NGSPICE_DLL',r'C:\Program Files\KiCad\10.0\bin\ngspice.dll' if sys.platform=='win32' else 'libngspice.so.0')
if sys.platform=='win32': dllpath=os.add_dll_directory(str(Path(lib).parent))
ng=c.CDLL(lib)
class Vec(c.Structure):
    _fields_=[('name',c.c_char_p),('type',c.c_int),('flags',c.c_short),
              ('real',c.POINTER(c.c_double)),('complex',c.c_void_p),('n',c.c_int)]
ng.ngGet_Vec_Info.restype=c.POINTER(Vec)
log=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def output(line,*_):
    log.append(line.decode(errors='replace'))
    return 0
ng.ngSpice_Init(output,None,None,None,None,None,None)
def run(net):
    log.clear()
    lines=[s.encode('ascii') for s in net.splitlines() if s.strip()]
    ng.ngSpice_Command(b'destroy all')
    code=ng.ngSpice_Circ((c.c_char_p*(len(lines)+1))(*lines,None))
    if code or ng.ngSpice_Command(b'run') or any('error' in s.lower() or 'aborted' in s.lower() for s in log):
        raise RuntimeError('\n'.join(log[-30:]))
def vector(name):
    v=ng.ngGet_Vec_Info(name.encode())
    if not v: raise ValueError((name,log[-8:]))
    v=v.contents
    return (c.c_double*v.n).from_address(c.addressof(v.real.contents))
if __name__=='__main__':
    run(Path('hv.cir').read_text())
    print(log[-10:])
    t=vector('time')
    print(len(t),t[-1])
    for name in ['hv','amp','raw','mon','fb']:
        v=vector(name)
        print(name,max(v),[round(v[int(i*len(v)/10)-1],6) for i in range(1,11)])

