from pathlib import Path
import os,csv,hashlib,subprocess
r=Path('.')
import pcbnew as k
b=k.LoadBoard('KiCad/M62V.kicad_pcb')
with open(r/'bench/pads.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['ref','pin','net','x_left_mm','y_top_mm','nearest_ground_probe'])
 pads=[(t.GetReference(),p.GetNumber(),p.GetNetname(),p.GetPosition().x/1e6-83.975,p.GetPosition().y/1e6-44.05) for t in b.GetFootprints() for p in t.Pads()]
 for a,p,n,x,y in sorted(pads):
  g=min(((u-x)**2+(v-y)**2,t) for t,_,m,u,v in pads if m=='GND' and t.startswith('TP'))[1]
  w.writerow([a,p,n,round(x,5),round(y,5),g])
with open(r/'bench/probes.csv','w',newline='') as f:
 w=csv.writer(f)
 data=list(csv.reader(open(Path(os.environ['REV'])/'M62U/bench/probes.csv')))
 w.writerow(data[0])
 refs=[row[:3] for row in data[1:]]
 for j in range(1,5):
  for i in [1,3,4]:
   ref=f'C{j}{i}'
   if [ref+'.1',ref,'1'] not in refs:refs.append([ref+'.1',ref,'1'])
 for label,ref,pin in refs:
  m,x,y=next((m,u,v) for t,p,m,u,v in pads if t==ref and p==pin)
  w.writerow([label,ref,pin,m.lstrip('/'),round(x,5),round(y,5)])
for _,a,p,n,x,y in list(csv.reader(open(r/'bench/probes.csv')))[1:]:
 if not any(t==a and pin==p and m.lstrip('/')==n and abs(u-float(x))<.001 and abs(v-float(y))<.001 for t,pin,m,u,v in pads):print('different',a,p,n,x,y)
