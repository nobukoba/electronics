import os,ctypes as c,zipfile,sys
from pathlib import Path
import numpy as np
folder=Path(os.getenv('KIBIN','C:/Program Files/KiCad/10.0/bin'))
handle=os.add_dll_directory(str(folder))
dll=c.CDLL(str(folder/'ngspice.dll'))
log=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def msg(s,*a):
 log.append(s.decode(errors='replace'))
 return 0
dll.ngSpice_Init(msg,None,None,None,None,None,None)
def cmd(s):
 dll.ngSpice_Command(s.encode())
cmd('set ngbehavior=psa')
short=c.create_unicode_buffer(1024)
c.windll.kernel32.GetShortPathNameW(str(folder.parent/'lib/ngspice'),short,len(short))
for cm in Path(short.value).glob('*.cm'):
 c.CDLL(str(cm))
 cmd('codemodel '+cm.as_posix())
class Vec(c.Structure):
 _fields_=[('name',c.c_char_p),('type',c.c_int),('flags',c.c_short),('real',c.POINTER(c.c_double)),('imag',c.POINTER(c.c_double)),('n',c.c_int)]
dll.ngGet_Vec_Info.restype=c.POINTER(Vec)
def get(n):
 p=dll.ngGet_Vec_Info(n.encode())
 if not p:raise ValueError(n)
 v=p.contents
 if v.real:return np.ctypeslib.as_array(v.real,(v.n,)).copy()
 return np.ctypeslib.as_array(v.imag,(v.n*2,)).copy().view(complex)
def lib(id):
 z=zipfile.ZipFile(Path(os.getenv('TI_MODELS','../../../../.eda'))/(id+'.zip'))
 s=z.read(next(f for f in z.namelist() if f.endswith('.lib'))).decode('latin1')
 return s[s.lower().index('.subckt'):]
def run(net,analysis,signals):
 cmd('destroy all')
 cmd('remcirc')
 log.clear()
 lines=[t.encode() for t in ('test\n.param temp=27\n'+net+'\n.end').splitlines() if t.strip()]
 dll.ngSpice_Circ((c.c_char_p*(len(lines)+1))(*lines,None))
 cmd(analysis)
 try:
  return [get(n) for n in signals.split()]
 except Exception:
  print('\n'.join(log[:30]+log[-10:]))
  raise
if __name__=='__main__':
 for net,model in [('X1 0 n out vp vm OPA695\nR1 n out 510\nR2 n in 1500','sboc036d'),('X1 in 0 vp vm out TLV3601','sbombz3')]:
  print(run('V1 vp 0 5\nV2 vm 0 -5\nVin in 0 1\nR3 out 0 100\n'+net+'\n'+lib(model),'op','out'))
  print('\n'.join(log[:6]))

