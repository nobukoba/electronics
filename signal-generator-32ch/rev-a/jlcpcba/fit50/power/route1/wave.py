"""32 simultaneous differential-equivalent channels, derived from the actual saved tracks.
One delay-weighted lossless line per conductor, split via loads. Not a full multiconductor model."""
from pathlib import Path
import json,sys,csv,math,subprocess,tempfile
import numpy as np
from scipy.special import ndtr
from scipy.spatial import cKDTree
sys.path.insert(0,'../../../../spice')
from field import section
tracks,pads,vias=json.load(open('sg32.json'))
geom=json.load(open('geometry.json'))
layers=['F.Cu','In3.Cu','B.Cu']
h=[0,.838,1.58]
def side(n):
 p=geom[n]
 for a,b in zip(p,p[1:]):
  z=a[2]
  if z!=b[2]:
   assert any(net==n and c==a[:2] for net,c,*_ in vias)
   yield 'via',abs(h[z]-h[b[2]]),None,None
  else:
   w,=[w for net,l,x,y,w in tracks if net==n and layers[z]==l and (x,y)==(a[:2],b[:2])]
   m=math.ceil(math.dist(a,b)/.1)
   xy=np.array(a)+(np.arange(m)[:,None]+.5)/m*(np.array(b)-a)
   yield z,math.dist(a,b),round(w*1000),xy
def line(n):
 mate=n[:-1]+('P' if n[-1]=='N' else 'N')
 tree=cKDTree(np.vstack([r[3] for r in side(mate) if r[0]!='via'])*[1,1,10])
 groups=[];ll=near=thin=0
 for z,l,w,xyz in side(n):
  ll+=l
  if z=='via':
   groups.append([z,l,82.,l*6.4]);continue
  dist=tree.query(xyz*[1,1,10])[0]
  near+=np.mean(dist<=.65)*l
  thin+=(w==100)*l
  for pitch,num in zip(*np.unique(np.select([dist<=.26,dist<=.4,dist<=.65],[230,320,480],default=1200),return_counts=True)):
   Z,t=section(z==1,w,max(100,int(pitch)-w))
   dl=l*num/len(xyz)
   if not groups or groups[-1][0]!=z:groups.append([z,0,0,0])
   r=groups[-1];r[1]+=dl;r[2]+=Z*dl*t;r[3]+=dl*t
 for r in groups:
  if r[0]!='via':r[2]/=r[3]
 return groups,[ll,sum(r[3] for r in groups),sum(r[0]=='via' for r in groups),near,thin]
lines={};table=[]
for i in range(32):
 pair=[]
 for pn in 'PN':
  n=f'/CH{i:02}_{pn}';lines[n],v=line(n);pair.append(v)
 p,m=pair
 table.append([i,*p,*m,abs(p[0]-m[0]),abs(p[1]-m[1])])
with open('lengths.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('ch P_mm P_ps P_vias P_near_mm P_thin_mm N_mm N_ps N_vias N_near_mm N_thin_mm delta_mm delta_ps'.split())
 w.writerows(np.round(table,5))
print('max length and delay mismatch',np.max(table,axis=0)[-2:]);print('same-layer within .65',sum(a[4]+a[9] for a in table)/sum(a[1]+a[6] for a in table))
def run(gap,heavy):
 amp,rt,rs,zc,rl,cl,cc,shrink,scale,ck=(247,.6,1000,110,95,5,.25,.2,1.10,1.5) if heavy else (350,.30,500,100,100,2,.05,0,1,.75)
 deck=['SG32 32ch differential equivalent','.options reltol=1e-4 method=trap']
 for ch in range(32):
  r=f'r{ch}';x=np.arange(0,31.01,.035);y=-np.ones_like(x)
  for i,u in enumerate([3,13,13+gap-shrink,23+gap]):
   y+=2*(-1)**i*ndtr((x-u-.065*ch/31)*1.683242/rt)
  y*=amp*(.01+1/rs)
  points='\n+ '.join(f'{a:.3f}n {b:.8f}m' for a,b in zip(x,y))
  deck.extend([f'V{ch} d{ch} 0 PWL({points})',f'R{ch} {r} 0 {rl}',f'C{ch} {r} 0 {cl}p'])
  if ch:deck.append(f'Ccross{ch} {r} r{ch-1} {cc}p')
  for pn in 'PN':
   n=pn+str(ch);a='a'+n
   deck.extend([f'G{n} 0 {a} d{ch} 0 .5',f'R{n} {a} 0 {2*rs}',f'C{n} {a} 0 .5p'])
   groups=lines[f'/CH{ch:02}_{pn}']
   total=sum(g[3] for g in groups)
   avg=sum(g[2]*g[3] for g in groups)/total
   viaC=sum(.1+(.16 if l<1 else .075) for z,l,Z,t in groups if z=='via')
   if viaC:deck.extend([f'Cv{n} {a} 0 {viaC/2}p',f'Cj{n} b0{n} 0 {viaC/2}p'])
   for j,(z,l,Z,t) in enumerate([('trace',0,avg,total)]):
    b=f'b{j}'+n

    deck.append(f'T{j}{n} {a} 0 {b} 0 Z0={2*Z*(1 if z=="via" else scale)} TD={t}p')
    a=b
   deck.extend([f'Cx{n} {a} 0 {ck/4}p',f'L{n} {a} c{n} 3.2n',f'Cy{n} c{n} 0 {ck/4}p',f'Tw{n} c{n} 0 {r} 0 Z0={2*zc} TD=1.5n'])
 deck+=['.save '+' '.join(f'v(r{ch})' for ch in range(32)),'.control','set wr_singlescale','tran 3p 30n 0 3p','wrdata run.dat '+' '.join(f'v(r{ch})' for ch in range(32)),'quit','.endc','.end']
 with tempfile.TemporaryDirectory() as td:
  Path(td,'model.cir').write_text('\n'.join(deck)+'\n')
  subprocess.run(['ngspice_con','-b','-o','log.txt','model.cir'],cwd=td,check=True,stdout=subprocess.DEVNULL)
  if not Path(td,'run.dat').exists():raise ValueError(Path(td,'log.txt').read_text()[-500:])
  data=np.loadtxt(Path(td,'run.dat')).T
 t=data[0]*1e9;assert t[-1]>29.99 and len(data)==33
 rows=[]
 for ch,v in enumerate(data[1:]*1000):
  widths=[]
  for th in [-100,0,100]:
   ix=np.flatnonzero(np.diff(v>th));tt=t[ix]+(th-v[ix])*(t[ix+1]-t[ix])/(v[ix+1]-v[ix])
   widths.append(round(tt[2]-tt[1],5) if len(tt)==4 else 0)
  rows.append(['heavy' if heavy else 'base',gap,ch,int(min(widths)>0),*widths])
 print(rows[0][:2],sum(r[3] for r in rows),np.min([r[4:] for r in rows],axis=0),flush=True)
 return rows
with open('waves.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case gap_ns ch split low_m100_ns low_zero_ns low_p100_ns'.split())
 for heavy in (False,True):
  for gap in (1,2):w.writerows(run(gap,heavy));f.flush()
