import sys,csv,re
from pathlib import Path
src=Path('../linked')
sys.path.insert(0,str(src.resolve()))
from compare import traces,calc,zones,db,np
exec((src/'tp_pulse.py').read_text(encoding='utf-8-sig').split('rows=[]')[0])
cases={n:src/n for n in ('tp_high','tp_extra','high','extra')}
cases.update({n:Path(n) for n in ('low_C','lid_off','loaded')})
data={n:traces(p/'full3') for n,p in cases.items()}
duration=min(u[0,-1,0] for u,i in data.values())
a=zones(2)['adjacent']
rows=[];spectra={}
for name,(u,i) in data.items():
 log=(cases[name]/'full3.log').read_text(errors='ignore')
 end=re.search(r'reached after (\d+) timesteps \(([-.\d]+)dB',log)
 assert end and float(end[2])<-47 and (cases[name]/'full3.npz').exists(),name
 for part in ['full','equal','75%']:
  count=len(u[0]) if part=='full' else int(np.searchsorted(u[0,:,0],duration*(.75 if part=='75%' else 1),side='right'))
  s=calc(u[:,:count],i[:,:count],2,limit=5500)
  env=db(s[a]).max(axis=0)
  edge=rise(pulse(s[3,:5000]))
  worst=max(abs(pulse(s[k,:5000])).max() for k in a)*1e6
  if part=='equal':spectra[name]=env
  row=[name,part,int(end[1]),float(end[2]),u[0,count-1,0]*1e9,edge,worst,db(s[3,349]),db(s[3,4999]),*[env[:x].max() for x in (350,1000,3000,5000)],1+env[:5000].argmax(),env[4499:].max(),4500+env[4499:].argmax()]
  rows.append([round(float(v),7) if isinstance(v,np.floating) else v for v in row])
  if part=='equal':print(rows[-1])
with open('field.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case window steps residual_dB ns leading_ns adjacent_uV_per_V S43_350_dB S43_5000_dB adj350_dB adj1000_dB adj3000_dB adj5000_dB worst_MHz adj4500to5500_dB peak_MHz'.split());w.writerows(rows)
with open('bands.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['MHz',*spectra])
 for k in range(0,5500,10):w.writerow([k+10,*[round(x[k:k+10].max(),4) for x in spectra.values()]])
