import re,uuid,csv
from pathlib import Path
s=Path('../q28/sg32.kicad_pcb').read_text('utf8')
loc={'C19':(38.55,42.32),'C20':(41.55,42.32),'C21':(44.55,42.32),'C59':(44.85,45.59),'C60':(40.05,45.59),'C62':(20.5,45.59)}
def fmt(x,y):return f'{100+x:.6f} {60+y:.6f}'
def move(m):
 a=m[0];r=re.search(r'\(property "Reference" "([^"]+)"',a)[1]
 if r not in loc:return a
 if r in ['C19','C20','C21']:a=re.sub(r'(\(at [-.\d]+ [-.\d]+) 90\)',r'\1)',a)
 return re.sub(r'\(at ([\d.]+) ([\d.]+)',lambda g:'(at '+fmt(*loc[r]),a,count=1)
s=re.sub(r'(?ms)^\t\(footprint .*?^\t\)$',move,s)
pat=r'(?ms)^\t\((segment|via)\n.*?^\t\)$'
extras=[]
def wire(net,w,*pts):
 for u,v in zip(pts,pts[1:]):
  ident=uuid.uuid5(uuid.NAMESPACE_URL,str((net,u,v)))
  extras.append(f'\t(segment\n\t\t(start {fmt(*u)})\n\t\t(end {fmt(*v)})\n\t\t(width {w})\n\t\t(layer "F.Cu")\n\t\t(net "/{net}")\n\t\t(uuid "{ident}")\n\t)')
for x in [37.775,40.775,43.775]:wire('1V0',.4,(x,42.32),(x,43.53))
def tracks(m):
 a=m[0];n=re.search(r'\(net "([^"]*)"',a)[1]
 def f(g):
  x,y=round(float(g[2])-100,6),round(float(g[3])-60,6)
  if n=='/GND' and x in [39,42,45] and y==42.2:x+=.325;y=42.32
  if n=='/GND' and x==21.975 and y==45.83:y=45.59
  if n=='/2V5' and abs(x-19.025)<.01 and y==45.83:y=45.59
  if n in ['/1V0','/GND'] and y==46.35 and x>38:y=45.59;x-=.15 if x>43 else 0
  if n=='/1V0' and x>=37.75 and y==43.8:y=43.53
  if n=='/1V8' and 'F.Cu' in a and 46.1<x<46.35 and y>43.6:y=43.51
  if n=='/1V8' and 17<x<25.01 and 43.65<y<43.9:y-=.24
  return f'({g[1]} {fmt(x,y)})'
 return re.sub(r'\((at|start|end) ([-\d.]+) ([-\d.]+)\)',f,a)
s=re.sub(pat,tracks,s)
k=s.index('\t(segment');s=s[:k]+'\n'.join(extras)+'\n'+s[k:]
Path('seed.kicad_pcb').write_text(s.replace('REV A   Q28','REV A   Q29'),'utf8')
with open('CPL-Q29.csv','w',newline='') as out:
 w=csv.writer(out)
 for row in csv.reader(open('../q28/CPL-Q28.csv')):
  r=row[0]
  if r in loc:row[1:]=[f'{loc[r][0]:g}',f'{60-loc[r][1]:g}','Top','0']
  w.writerow(row)
