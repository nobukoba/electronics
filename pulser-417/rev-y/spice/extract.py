from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
p=here/'Y.cir'
s=p.read_text()
matrix=np.loadtxt(here.parent/'em/jlc-matrix.csv',delimiter=',',skiprows=1,usecols=range(7,14))[-7:]
nodes=['pin','post','ac','mid','match','base','outg']
lines=[]
for i,n in enumerate(nodes):
    lines.append(f'Cpcb{i} {n} vp {matrix[i].sum():.10f}p')
    for j in range(i):lines.append(f'Ccouple{i}{j} {n} {nodes[j]} {-matrix[i,j]:.10f}p')
p.write_text(s[:s.index('Cpcb0')]+'\n'.join(lines)+'\n'+s[s.index('R7 pin'):])

import re
y=np.loadtxt(here.parent/'em/yee.csv',delimiter=',',skiprows=1)[-1]
z0=(y[5]+y[6])/2
delay=4.4*y[7]
p.write_text(re.sub('(?m)^Tpad .*',f'Tpad bstart vp bend vp Z0={z0:.6f} TD={delay:.6f}p',p.read_text()))
