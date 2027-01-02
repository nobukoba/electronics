from pathlib import Path
import numpy as np,csv
def read(p):
 data=list(csv.reader(open(p)))
 assert len(data)==11520
 assert all(int(x)==164500+1000*k and int(y,16)^int(z,16)==0xffffffff for k,(x,y,z) in enumerate(data))
 return np.array([int(y,16) for x,y,z in data],np.uint32)
a,b=read('work/pads.csv'),read('xsim/work/pads.csv')
want=np.zeros(11520,np.uint32)
for k in range(90):
 j=k%45
 m=([0,0x55555555,0xaaaaaaaa,0x80000001]+[0xffffffff]*8+[0])[j] if j<=12 else 1<<(j-13)
 for bit in (0,11+k//45):
  x=k*128+16+(j-4)%8+bit
  want[x:x+10]=m
for name,v in [('Icarus/reference',a),('Vivado XSim/UNISIM',b)]:
 delays=[i for i in range(17) if np.array_equal(np.r_[np.zeros(i,np.uint32),want][:len(v)],v)]
 assert len(delays)==1, (name,delays)
 print(name,'matched',len(v)*32,'differential samples; extra alignment vs reference (ns)',delays[0])
