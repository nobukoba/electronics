import numpy as np,zipfile,hashlib,re,csv
from pathlib import Path
z=Path('../LVDS16-TrialT.zip')
assert hashlib.sha256(z.read_bytes()).hexdigest()=='6a7d77539fc4caec976d5e3cc83053cf6fa663df924effd6af5c9128933fd551'
with zipfile.ZipFile(z) as f:
 for p in f.namelist():
  if not p.endswith('.drl'):continue
  s=f.read(p).decode().replace('\r','')
  if 'NPTH' in p:
   assert 'NonPlated' in s and 'T1C3.400' in s and len(re.findall('^X',s,re.M))==4
  else:
   assert 'T3C0.900' in s
   xy=np.array(re.findall(r'^X([\d.]+)Y(-[\d.]+)$',s.split('\nT3\n')[1].split('\nT5\n')[0],re.M),float)
   target=[[63+6.6*i+x,-84.3+y] for i in range(16) for x,y in [(0,0),(-1.25,-1.25),(-1.25,1.25),(1.25,-1.25),(1.25,1.25)]]
   assert len(xy)==80 and max(min(np.linalg.norm(xy-a,axis=1)) for a in target)<.001
   assert s.count('G85')==7 and s.split('\nT2\n')[1].split('\nT4\n')[0].count('G85')==4
  print(p,'OK')
print('seat gap mm',1.6-1.5384*np.array([.9,1,1.1]))
print('pin diametral margin mm',.82-.6*np.sqrt(2),.82-.8)
print('duty, VCC, abs(VNEG), input A, pump A, board W, K/W for +30 K')
for d in [0,.5,1]:
 a=1.683
 b=4*(.014+d*(a/97+.0033))
 i=16*(.014+.006+.00035+d*.0033)+4*(b+.0001)
 v=5-.34-i*.235
 w=(5-.1*i)*i-16*d*(a*50/97)**2/50
 print(d,*np.round([v,v-3.65*b,i,b,w,30/w],5))
for n in [16,15]:
 def read(k):return np.genfromtxt(k+str(n)+'.csv',delimiter=',',skip_header=1)
 a,b=read('bank'),read('coarse')
 print(n,'min/max,delta max',a[:n].min(0),a[:n].max(0),abs(a[:n]-b[:n]).max(0),'skew ps',1000*np.ptp(a[:n,5]))
 if n==15:print('idle',a[-1])
for mode in ['wide','fine']:
 r=Path('em/'+mode+'3/result.npz')
 if r.exists():
  s=np.load(r)['S']
  print(mode,'1 GHz dB',20*np.log10(abs(s[:,99])))
