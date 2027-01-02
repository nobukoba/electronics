import re,csv,uuid
from pathlib import Path
s=Path('../q29/sg32.kicad_pcb').read_text('utf8')
d=.4
def fmt(x,y):return f'{100+x:.6f} {60+y:.6f}'
shift={r:d for r in 'J1 H3 H4 C62'.split()}
shift.update({r:.12 for r in 'C67 C69 C66 C64 C61'.split()})
shift.update(C59=.39,C60=.39)
def move(m):
 a=m[0];r=re.search(r'\(property "Reference" "([^"]+)"',a)[1]
 if r=='L3':
  return a.replace('(at 104.4 106.2)','(at 105.1 105.6 180)').replace('1.35 0)','1.35 0 180)')
 if r=='C13':return a.replace('(at 105.7 110)','(at 104.7 109.6)')
 if r not in shift:return a
 return re.sub(r'\(at ([\d.]+) ([\d.]+)',lambda g:'(at '+fmt(float(g[1])-100,float(g[2])-60-shift[r]),a,count=1)
s=re.sub(r'(?ms)^\t\(footprint .*?^\t\)$',move,s)
extras=[]
def wire(net,w,*pts):
 for u,v in zip(pts,pts[1:]):
  ident=uuid.uuid5(uuid.NAMESPACE_URL,str((net,u,v)))
  extras.append(f'\t(segment\n\t\t(start {fmt(*u)})\n\t\t(end {fmt(*v)})\n\t\t(width {w})\n\t\t(layer "F.Cu")\n\t\t(net "/{net}")\n\t\t(uuid "{ident}")\n\t)')
wire('SW3',.65,(9.8625,45.95),(6.45,45.95))
wire('2V5',.8,(3.75,45.6),(3.75,47.2),(4.75,48.2),(7.8,48.2),(8.3,47.7),(14.95,47.7))
wire('2V5',.6,(3.75,47.2),(3.75,49.6))
def tracks(m):
 a=m[0];n=re.search(r'\(net "([^"]*)"',a)[1]
 if n=='/SW3' or (n=='/2V5' and 'F.Cu' in a and re.search(r'\((?:start|end) 10[457]\.',a)):return ''
 def f(g):
  x,y=round(float(g[2])-100,6),round(float(g[3])-60,6)
  if n=='/GND' and y==50 and x in [6.65,7.6]:x-=1;y-=.4
  if n.startswith('/CH'):y-=d*min(1,max(0,(y-40)/9))
  elif x>16.4 and y>42.82:
   if n=='/2V5' and y==47.7:y=47.85
   elif y>47:y-=d
   elif x<23 or 37<x<47.4:y-=.46*min(1,(y-42.82)/1.25)
   else:y-=.12
  return f'({g[1]} {fmt(x,y)})'
 return re.sub(r'\((at|start|end) ([-\d.]+) ([-\d.]+)\)',f,a)
s=re.sub(r'(?ms)^\t\((segment|via)\n.*?^\t\)$',tracks,s)
k=s.index('\t(segment');s=s[:k]+'\n'.join(extras)+'\n'+s[k:]
s=s.replace('REV A   Q29','REV A   Q30').replace('100 120)','100 119.6)').replace('175 120)','175 119.6)').replace(' 119.65)',' 119.25)')
Path('seed.kicad_pcb').write_text(s,'utf8')
with open('CPL-Q30.csv','w',newline='') as out:
 w=csv.writer(out)
 for i,row in enumerate(csv.reader(open('../q29/CPL-Q29.csv'))):
  r=row[0]
  if i:row[2]=f'{float(row[2])-d+shift.get(r,0):g}'
  if r=='C13':row[1:3]=['4.7','10']
  if r=='L3':row[1:]=['5.1','14','Top','180']
  w.writerow(row)



