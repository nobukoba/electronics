"""Passive 16-port audit; 10 MHz grid, local frequency refinement for narrow maxima."""
from pathlib import Path
import numpy as np, re, csv,zipfile
from measure import traces,spec,zones,db
f=np.arange(1,501)*1e7
def name(n):return ('IN' if n<8 else 'OUT')+str(1+(n%8)//2)+('_pcb' if n%2 else '_cable')
def score(s,j):
 ix=zones(j)['adjacent']
 a=abs(s[ix])
 w,k=np.unravel_index(a.argmax(),a.shape)
 pulse=(1.65 if j<8 else -.8)*.2*np.sinc(f*20e-9)*np.exp(-.5*(2*np.pi*f*1e-9/2.5631)**2-2j*np.pi*f*35e-9)
 v=np.fft.irfft(np.c_[np.zeros(len(ix)),s[ix]*pulse],n=10000,axis=1)*1e10
 return [db(a[:,:100].max()),db(a[:,:300].max()),db(a.max()),abs(v).max(),ix[w],k]
def write(path,fields,rows):
 with open(path+'.csv','w',newline='') as fp:
  w=csv.writer(fp);w.writerow(fields.split());w.writerows(rows)
def analyze(n):
 j=int(re.search('[0-9]+',n)[0])-1
 raw=Path(n+'.log').read_text(encoding='utf-8-sig')
 residual=re.findall(r'\(\s*(-\s*[\d.]+)dB\)',raw)[-1].replace(' ','')
 u,i=traces(n)
 s=spec(u,i,f,j)
 scores=score(s,j)
 ix=zones(j)['adjacent']
 def peak(part):
  # FFT only finds the starting interval. Correct the current sample offset.
  dt=u[0,1,0]-u[0,0,0]
  fft_n=131072
  fr=np.fft.rfftfreq(fft_n,dt)
  keep=(fr>=1e7)&(fr<=5e9)
  n0=int(u.shape[1]*part)
  w=np.ones(n0);m=int(.25*n0)
  w[-m:]=.5+.5*np.cos(np.linspace(0,np.pi,m))
  def ft(q):
   return np.fft.rfft(q[:,:n0,1]*w,fft_n,axis=1)[:,keep]*np.exp(-2j*np.pi*fr[keep]*q[0,0,0])
  U=ft(u);I=ft(i)
  ampl=abs(2*U[ix]/(U+50*I)[j])
  center=round(fr[keep][ampl.max(axis=0).argmax()]/1e6*4)/4
  ff=np.arange(max(10,center-5),min(5000,center+5)+.01,.25)
  a=abs(spec(u,i,ff*1e6,j,part)[ix])
  row,col=np.unravel_index(a.argmax(),a.shape)
  return name(ix[row]),ff[col],db(a.max())
 p=peak(1)
 slow=score(spec(u,i,f,j,.75),j)
 short=peak(.75)
 return [n,name(j),round(u[0,-1,0]*1e9,4),int('RunFDTD: end-criteria' in raw),float(residual),*np.round(scores[:4],5),p[0],p[1],round(p[2],4),round(short[-1]-p[-1],5),round(slow[0]-scores[0],5),round(slow[3]-scores[3],6),round(np.max(np.sum(abs(s)**2,axis=0)),6),*np.round([db(abs(s[j,:100]).max()),db(abs(s[j^1,:100]).min()),db(abs(s[j^1,:]).min()),db(abs(s[zones(j)['opposite'],:100]).max()),db(abs(s[zones(j)['opposite']]).max())],5)],s
runs=['full'+str(x) for x in range(1,17)]+['fine5','loss5','fineloss5','floating5','loaded5']
rows=[];S=[]
for n in runs:
 if Path(n+'.npz').exists():
  r,s=analyze(n);rows.append(r)
  if n.startswith('full'):S.append(s)
write('audit','run source ns residual_pass last_dB adj1_dB adj3_dB adj5_dB adj_pulse_uV local_target local_MHz local_dB delta75_local_dB delta75_1GHz_dB delta75_uV max_sum_sq refl1_dB minThru1_dB minThru5_dB opposite1_dB opposite5_dB',rows)
if len(S)==16:
 M=np.stack(S,axis=1)
 out=[]
 for k in range(16):
  for grp in ('adjacent','opposite'):
   selected=zones(k)[grp]
   for act in ['IN','OUT']:
    js=[j for j in selected if name(j).startswith(act) and (j%2==int(act=='OUT'))]
    if not js:continue
    pulse=(1.65 if act=='IN' else -.8)*.2*np.sinc(f*20e-9)*np.exp(-.5*(2*np.pi*f*1e-9/2.5631)**2-2j*np.pi*f*35e-9)
    v=np.fft.irfft(np.c_[np.zeros(len(js)),M[k,js]*pulse],n=10000,axis=1)*1e10
    out.append([name(k),grp,' '.join(map(name,js)),abs(v.sum(0)).max(),abs(v).max(1).sum()])
 write('simultaneous','target region driven synchronous_uV absolute_sum_uV',out)
 sv=np.linalg.svd(M.transpose(2,0,1),compute_uv=False)[:,0]
 rd=abs(M-M.swapaxes(0,1)).max(axis=(0,1))
 write('quality','MHz sigma_max max_abs_reciprocity_error',zip(f/1e6,sv,rd))
 print('max singular, max reciprocity difference',sv.max(),rd.max())
 with open('MGR-TP.s16p','w',encoding='ascii') as fp:
  print('! MGR-TP board + MG57 enclosure passive simulation, tapered, nominal grid',file=fp)
  for j in range(16):print('! Port[%d] = %s'%(j+1,name(j)),file=fp)
  print('# Hz S RI R 50',file=fp)
  for k,s in enumerate(M.transpose(2,0,1)):
   for j,row in enumerate(s):
    for l in range(0,16,4):
     print(str(int(f[k])) if l==j==0 else ' ',*['%.8e %.8e'%(z.real,z.imag) for z in row[l:l+4]],file=fp)
 data=np.fromstring(' '.join(l for l in Path('MGR-TP.s16p').read_text().splitlines() if not l.startswith(('!','#'))),sep=' ').reshape(500,513)
 assert np.max(abs((data[:,1::2]+1j*data[:,2::2]).reshape(-1,16,16).transpose(1,2,0)-M))<1e-8
 with zipfile.ZipFile('MGR-TP-s16p.zip','w',8) as z:z.write('MGR-TP.s16p')
