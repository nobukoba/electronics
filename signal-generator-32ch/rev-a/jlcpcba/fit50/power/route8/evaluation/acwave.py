"""32 simultaneous differential-equivalent channels, derived from the actual saved tracks.
One delay-weighted line per layer interval, explicit via loads. Not a full multiconductor model."""
from pathlib import Path
import json,sys,csv,math,subprocess,tempfile
import numpy as np
from scipy.special import ndtr
from scipy.spatial import cKDTree
sys.path.insert(0,'../../../../../spice')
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
  thin+=(w<=110)*l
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
def run(heavy):
 amp,rt,rs,zc,rl,cl,cc,shrink,scale,ck=(247,.6,1000,110,95,5,.25,.2,1.10,1.5) if heavy else (350,.30,500,100,100,2,.05,0,1,.75)
 deck=['SG32 32ch differential equivalent','.options reltol=1e-4 method=trap']
 for ch in range(32):
  r=f'r{ch}'
  deck.extend([f'V{ch} d{ch} 0 AC 1 {-0.0}',f'R{ch} {r} 0 {rl}',f'C{ch} {r} 0 {cl}p'])
  if ch:deck.append(f'Ccross{ch} {r} r{ch-1} {cc}p')
  for pn in 'PN':
   n=pn+str(ch);a='a'+n
   deck.extend([f'G{n} 0 {a} d{ch} 0 .5',f'R{n} {a} 0 {2*rs}',f'C{n} {a} 0 .5p'])
   for j,(z,l,Z,t) in enumerate(lines[f'/CH{ch:02}_{pn}']):
    b=f'b{j}'+n
    if z=='via':deck.extend([f'Cv{j}{n} {a} 0 .1p',f'Cj{j}{n} {b} 0 {.16 if l<1 else .075}p'])
    deck.append(f'T{j}{n} {a} 0 {b} 0 Z0={2*Z*(1 if z=="via" else scale)} TD={t}p')
    a=b
   deck.extend([f'Cx{n} {a} 0 {ck/4}p',f'L{n} {a} c{n} 3.2n',f'Cy{n} c{n} 0 {ck/4}p',f'Tw{n} c{n} 0 {r} 0 Z0={2*zc} TD=1.5n'])
 deck+=['.save '+' '.join(f'v(r{ch})' for ch in range(32)),'.control','set wr_singlescale','ac lin 769 1 12G','wrdata run.dat '+' '.join(f'v(r{ch})' for ch in range(32)),'quit','.endc','.end']
 with tempfile.TemporaryDirectory() as td:
  Path(td,'model.cir').write_text('\n'.join(deck)+'\n')
  subprocess.run(['ngspice_con','-b','-o','log.txt','model.cir'],cwd=td,check=True,stdout=subprocess.DEVNULL)
  if not Path(td,'run.dat').exists():raise ValueError(Path(td,'log.txt').read_text()[-500:])
  data=np.loadtxt(Path(td,'run.dat')).T
 assert data.shape==(65,769) and data[0,-1]>11.999e9
 tf=data[1::2]+1j*data[2::2]
 np.save('heavy.npy' if heavy else 'base.npy',tf)
 t=np.arange(32000)*.002
 rows=[]
 for gap in (1,2):
  y=-np.ones_like(t)
  for i,u in enumerate([8,18,18+gap-shrink,28+gap]):
   y+=2*(-1)**i*ndtr((t-u)*1.683242/rt)
  y*=amp*(.01+1/rs)
  vs=np.fft.irfft(tf*np.fft.rfft(y)[None,:769],n=len(t))
  if '--plot' in sys.argv:
   ax=axes[int(heavy),gap-1]
   mask=(t>=18.7)&(t<=23.3)
   ax.plot(t[mask]-20,vs[:,mask].T,lw=.7,color='#007f85' if not heavy else '#b14026',alpha=.45)
   ax.axhspan(-100,100,color='#e8ebed',zorder=-2)
   ax.axhline(-100,color='#364c60',lw=.8,ls='--')
   ax.set_title(('Heavy load' if heavy else 'Base load')+f'    /    {gap} ns gap',loc='left')
   ax.set_ylim(-500,500);ax.set_xlim(-1.25,3.25)
   if gap==1:ax.set_ylabel('Differential voltage (mV)')
   if heavy:ax.set_xlabel('Time relative to 20 ns (ns)')
  for ch,v in enumerate(vs):
   widths=[]
   for th in [-100,0,100]:
    ix=np.flatnonzero(np.diff(v>th));tt=t[ix]+(th-v[ix])*(t[ix+1]-t[ix])/(v[ix+1]-v[ix])
    widths.append(round(tt[2]-tt[1],5) if len(tt)==4 else 0)
   rows.append(['heavy' if heavy else 'base',gap,ch,int(min(widths)>0),*widths])
  print(rows[-1][:2],sum(r[3] for r in rows[-32:]),np.min([r[4:] for r in rows[-32:]],axis=0),flush=True)
 return rows
if '--plot' in sys.argv:
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(2,2,figsize=(10,6),layout='constrained')
 fig.suptitle('SG32   /   32 simulated receiver waveforms   /   ROUTE8',fontsize=15)
with open('acwaves.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case gap_ns ch split low_m100_ns low_zero_ns low_p100_ns'.split())
 for heavy in (False,True):
  w.writerows(run(heavy));f.flush()
if '--plot' in sys.argv:fig.savefig('receivers.png',dpi=160)
