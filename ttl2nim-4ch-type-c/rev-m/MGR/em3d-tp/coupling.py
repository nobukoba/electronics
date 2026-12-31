"""Plot the two most strongly coupled front ports. Run after batch.py."""
from pathlib import Path
import numpy as np,csv
from measure import traces,db,spec
f=np.unique(np.r_[np.arange(10,5001,10),np.arange(3300,3700.1,.25)])
paths=[('full5','標準格子','#06786e'),('fine5','細分割','#1660ac'),('loss5','樹脂の損失 1/10','#c1561b')]
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="524" viewBox="0 0 1160 524" font-family="sans-serif" fill="#193853"><rect width="100%" height="100%" fill="#f3f7fa"/>']
def txt(x,y,t,size=15,align='start',extra=''):
 s.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" {extra}>{t}</text>')
txt(34,45,'IN3 → IN2   /   ケーブル側の結合',23,'start','font-weight="bold"')
curves=[]
for j,(n,label,c) in enumerate(paths):
 u,i=traces(n)
 z=np.concatenate([db(spec(u,i,h*1e6,4)[2]) for h in np.array_split(f,14)])
 curves.append(z)
 x=550+177*j
 s.append(f'<path d="M{x} 39h26" stroke="{c}" stroke-width="4"/>')
 txt(x+34,44,label)
with open('coupling.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow('MHz normal_dB fine_dB low_loss_dB'.split());w.writerows(np.round(np.c_[f,*curves],6))
for p,(l,r,b,t,step) in enumerate([(0,5000,-140,-20,1000),(3300,3700,-100,-20,100)]):
 x0=81+567*p
 def X(a):return x0+(a-l)*462/(r-l)
 def Y(a):return 440-(a-b)*340/(t-b)
 txt(x0,83,'10 MHz – 5 GHz' if not p else '3.3 – 3.7 GHz',17)
 for y in range(b,t+1,20):
  s.append(f'<path d="M{x0} {Y(y)}h462" stroke="'+('#b14842' if y==-40 else '#cddce5')+'" stroke-dasharray="6 3"/>')
  txt(x0-10,Y(y)+5,str(y),14,'end')
 for x in range(l,r+1,step):
  s.append(f'<path d="M{X(x)} 100v340" stroke="#dfe8f0"/>')
  txt(X(x),466,f'{x/1000:g}',14,'middle')
 s.append(f'<clipPath id="p{p}"><rect x="{x0}" y="100" width="462" height="340"/></clipPath>')
 txt(x0+231,498,'周波数  (GHz)',15,'middle')
 txt(x0-30,83,'dB',13,'end')
 for z,(_,_,c) in zip(curves,paths):
  pts=' '.join(f'{X(a):.2f},{Y(q):.2f}' for a,q in zip(f,z) if l<=a<=r)
  s.append(f'<polyline clip-path="url(#p{p})" points="{pts}" stroke="{c}" stroke-width="2" fill="none"/>')
s.append('</svg>')
Path('coupling.svg').write_text('\n'.join(s),encoding='utf8')
