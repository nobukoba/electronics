import csv,math,re
from pathlib import Path
s=Path('dfm/gerbers/M62M-F_Paste.gtp').read_text()
def area(w,h,r=.05):return w*h-(4-math.pi)*r**2
def aperture(n):
 r,*a=map(float,re.search('%ADD'+str(n)+r'RoundRect,([^*]+)',s).group(1).split('X'));x=a[:-1:2];y=a[1:-1:2]
 return area(max(x)-min(x)+2*r,max(y)-min(y)+2*r,r)
def elbow(n):
 pts=list(map(float,re.search('%AMFreePoly'+str(n)+r'\*\s*4,1,9,([^$]+)',s).group(1).strip(',').split(',')))
 p=list(zip(pts[::2],pts[1::2]))
 return abs(sum(x*b-y*a for (x,y),(a,b) in zip(p,p[1:])))/2
assert all(abs(elbow(k)-elbow(0))<1e-7 for k in range(4))
with open('dfm/stencil.csv','w',newline='') as g:
 w=csv.writer(g);w.writerow('pads TI_example_mm2 M62M_mm2 ratio_100um ratio_80um_vs_TI100um equal_volume_um'.split())
 for label,a,b in [('DPY',area(.3,.5),aperture(16)),('RPW 1/4/7/10',.6*.275+.225*(.65-.275)-(4-math.pi)*.05**2,elbow(0)),('RPW 2/3/8/9',area(.6,.25),aperture(18)),('RPW 5/6',2*area(.28,1.06),aperture(20))]:
  w.writerow([label,*[round(v,5) for v in (a,b,b/a,.8*b/a,100*a/b)]])
def metrics(n):
 m=re.search(r'%ADD'+str(n)+r'(\w+),([^*]+)',s)
 kind=m[1];v=list(map(float,m[2].split('X')))
 if kind=='RoundRect':
  r=v[0];x=v[1:-1:2];y=v[2:-1:2];u=max(x)-min(x);h=max(y)-min(y)
  return aperture(n),2*(u+h)+2*math.pi*r
 if kind=='O':
  w,h=sorted(v);return w*(h-w)+math.pi*w*w/4,2*(h-w)+math.pi*w
 assert kind.startswith('FreePoly')
 k=int(kind[-1]);t=list(map(float,re.search('%AMFreePoly'+str(k)+r'\*\s*4,1,9,([^$]+)',s).group(1).strip(',').split(',')))
 p=list(zip(t[::2],t[1::2]))
 return elbow(k),sum(math.dist(a,b) for a,b in zip(p,p[1:]))
rows=[]
for line in s.splitlines():
 if line.startswith('%TO.C,'):ref=line[6:-2]
 if re.fullmatch(r'D\d+\*',line):n=int(line[1:-1])
 if line.endswith('D03*'):
  x,y=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups())
  a,b=metrics(n);local=80 if ref in ['U2','U3']+['D'+str(i) for i in range(2,14)] else 100
  rows.append([ref,x/1e6,y/1e6,n,a,b,a/(.1*b),80*a,100*a,120*a,local,.8*local*a,local*a,.5*local*a])
assert len(rows)==s.count('D03*') and len(set((r[1],r[2]) for r in rows))==len(rows)
with open('dfm/paste.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('ref x_mm y_mm Dcode mm2 perimeter_mm area_ratio_100um nL80 nL100 nL120 proposed_um nL_at80pct nL_at100pct metal_nL_if50volpct_full_transfer'.split())
 for row in rows:w.writerow([row[0],*[round(a,6) for a in row[1:]]])
print(len(rows),len(set(r[0] for r in rows)),min(rows,key=lambda r:r[6]),[sum(r[k] for r in rows) for k in [7,8,9,11,12,13]])
print([r for r in rows if r[3]==35][:1])
# Additional 100 um stencil proposal. Preserve original orientation of each macro.
import zipfile
original=rows
assert {r[0] for r in rows if r[3] in [16,23,36]}=={'D'+str(k) for k in range(2,14)}
def change(m):
 n=int(m[1]);v=list(map(float,m[2].split('X')))
 def dim(x):
  a=abs(x)
  b={.12:.1,.22:.2}[a] if n in (16,23,36) else ({.2852:.25,.1102:.075}[a] if n==18 else {.1292:.09,1.1792:.48}[a])
  return math.copysign(b,x)
 return '%%ADD%dRoundRect,0.050000X'%n+'X'.join('%.6f'%dim(x) for x in v[1:-1])+'X0*%'
s=re.sub(r'%ADD(16|23|36|18|20)RoundRect,([^*]+)\*%',change,s)
factor=(.24723/elbow(0))**.5
s=re.sub(r'4,1,9,([^$]+)\$1',lambda m:'4,1,9,'+','.join('%.6f'%(float(x)*factor) for x in m[1].strip(',').split(','))+',$1',s)
new=[]
for line in s.splitlines():
 if re.fullmatch(r'D\d+\*',line):n=int(line[1:-1])
 if n==20 and line.endswith('D03*'):
  x,y=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups())
  new.extend(['X%dY%dD03*'%(x,y+dy) for dy in [-630000,630000]])
 elif n==35 and line.endswith('D03*'):continue # J9 tabs separate operation
 else:new.append(line)
s='\n'.join(new)+'\n'
assert s.count('D03*')==256
with zipfile.ZipFile('dfm/CAM-review-only.zip','w',zipfile.ZIP_DEFLATED) as z:z.writestr('alternate-100um.gtp',s)
rows=[]
for line in s.splitlines():
 if line.startswith('%TO.C,'):ref=line[6:-2]
 if re.fullmatch(r'D\d+\*',line):n=int(line[1:-1])
 if line.endswith('D03*'):
  x,y=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups())
  a,b=metrics(n)
  rows.append([ref,x/1e6,y/1e6,n,a,b,10*a/b,80*a,100*a,50*a])
assert len(rows)==256 and len(set((r[1],r[2]) for r in rows))==256
print('100um alt',sum(r[8] for r in rows),min(r[6] for r in rows))
with open('dfm/alternate.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('ref x_mm y_mm Dcode mm2 perimeter_mm area_ratio_100um nL_at80pct nL_at100pct metal_nL_if50volpct_full_transfer'.split())
 for row in rows:w.writerow([row[0],*[round(a,7) for a in row[1:]]])
